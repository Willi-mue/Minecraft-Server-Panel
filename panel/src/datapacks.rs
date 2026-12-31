//! Data packs (Vanilla and Paper): a library outside the world plus installed copies in the world.
//!
//! - Library: `<DATA_DIR>/datapacks/` keeps every uploaded pack, independent of the world (survives
//!   "New world" and restores) and shared by all servers of the panel.
//! - World: `<world>/datapacks/` holds copies of the installed packs; this is what Minecraft loads.
//!   A folder pack is put there as `<name>.zip`: Minecraft reads every single file of a folder on each
//!   `/reload`, which takes so long on a Docker Desktop mount that Paper stops the server. The panel
//!   still calls the pack `<name>`. `zip_folders` converts folders before each start.
//! - Enabled/disabled is per world and lives in level.dat (`Data.DataPacks.Enabled/Disabled`, ids
//!   like `file/<name>`). A pack in the world folder that is in neither list is new and gets enabled
//!   on the next start or `/reload`. While the server runs, packs are switched with `/datapack`;
//!   while it is stopped, level.dat is edited directly.

use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet};
use std::fs;
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{LazyLock, Mutex};
use std::time::SystemTime;

use regex::Regex;
use serde_json::{Value, json};
use sha1::{Digest, Sha1};

use crate::config::cfg;
use crate::error::{Error, Result};
use crate::instances::Instance;
use crate::nbt::{self, Compound, Tag};
use crate::util::{copy_tree, lock, remove_path, strip_bom, with_suffix};
use crate::{backup, invalid, warn, world};

pub const MAX_UPLOAD: u64 = 100 * 1024 * 1024;
// No quotes or backslashes (the name goes into a quoted console command), no path separators
static NAME_RE: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[\w\-. ()+\[\]!&',]{1,100}$").unwrap());

pub fn library() -> PathBuf {
    cfg().data_dir.join("datapacks")
}

/// The world's datapacks folder.
pub fn folder(inst: &Instance) -> PathBuf {
    inst.server_dir()
        .join(backup::level_name(inst))
        .join("datapacks")
}

/// The pack's id in level.dat and for `/datapack`.
pub fn pack_id(inst: &Instance, name: &str) -> String {
    file_id(&world_file(inst, name))
}

fn file_id(path: &Path) -> String {
    format!("file/{}", path.file_name().unwrap_or_default().to_string_lossy())
}

/// Where a pack lies in the world: a folder pack of the library as zip, unless the world still has the folder.
fn world_file(inst: &Instance, name: &str) -> PathBuf {
    let path = folder(inst).join(name);
    if library().join(name).is_dir() && !path.is_dir() {
        return with_suffix(&path, ".zip");
    }
    path
}

/// The world's packs by their name in the panel (the reverse of `world_file`).
fn world_entries(inst: &Instance) -> BTreeMap<String, PathBuf> {
    let packs = entries(&folder(inst));
    let name_of = |file: &String| match file.strip_suffix(".zip") {
        Some(n) if library().join(n).is_dir() && !packs.contains_key(n) => n.to_string(),
        _ => file.clone(),
    };
    packs.iter().map(|(f, p)| (name_of(f), p.clone())).collect()
}

/// The library's packs. A folder wins over a zip of the same name: both would be the same file in the world.
fn library_entries() -> BTreeMap<String, PathBuf> {
    let packs = entries(&library());
    let hidden = |f: &str| f.strip_suffix(".zip").is_some_and(|n| packs.get(n).is_some_and(|p| p.is_dir()));
    packs.iter().filter(|(f, _)| !hidden(f)).map(|(f, p)| (f.clone(), p.clone())).collect()
}

pub fn validate_name(name: &str) -> Result<String> {
    if !NAME_RE.is_match(name)
        || name.starts_with('.')
        || name.ends_with(".part")
        || name.ends_with(".tmp")
    {
        return invalid!("Invalid data pack name");
    }
    Ok(name.to_string())
}

fn existing(path: PathBuf, name: &str, where_: &str) -> Result<PathBuf> {
    validate_name(name)?;
    if !path.exists() {
        return Err(Error::NotFound(format!(
            "Data pack {name} is not in the {where_}"
        )));
    }
    Ok(path)
}

/// Installed copy in the world.
pub fn path_of(inst: &Instance, name: &str) -> Result<PathBuf> {
    existing(world_file(inst, name), name, "world")
}

pub fn library_path(name: &str) -> Result<PathBuf> {
    existing(library().join(name), name, "library")
}

// ---------- reading ----------

/// pack.mcmeta description: plain string or text component(s).
fn text(desc: &Value) -> String {
    match desc {
        Value::String(s) => s.clone(),
        Value::Array(a) => a.iter().map(text).collect(),
        Value::Object(o) => {
            text(o.get("text").unwrap_or(&Value::Null))
                + &text(o.get("extra").unwrap_or(&Value::Null))
        }
        _ => String::new(),
    }
}

/// A file at the top of a folder or zip pack, at most `limit` bytes.
fn read_top(path: &Path, name: &str, limit: u64) -> Option<Vec<u8>> {
    let mut buf = Vec::new();
    if path.is_dir() {
        fs::File::open(path.join(name))
            .ok()?
            .take(limit + 1)
            .read_to_end(&mut buf)
            .ok()?;
    } else {
        let mut zf = zip::ZipArchive::new(fs::File::open(path).ok()?).ok()?;
        let f = zf.by_name(name).ok()?;
        f.take(limit + 1).read_to_end(&mut buf).ok()?;
    }
    (buf.len() as u64 <= limit).then_some(buf)
}

fn mcmeta(path: &Path) -> Option<Value> {
    let raw = read_top(path, "pack.mcmeta", 1024 * 1024)?;
    let meta: Value = serde_json::from_slice(strip_bom(&raw)).ok()?;
    meta.is_object().then_some(meta)
}

const ICON_LIMIT: u64 = 512 * 1024;

fn has_icon(path: &Path) -> bool {
    if path.is_dir() {
        return path.join("pack.png").is_file();
    }
    fs::File::open(path)
        .ok()
        .and_then(|f| zip::ZipArchive::new(f).ok())
        .is_some_and(|mut z| z.by_name("pack.png").is_ok())
}

/// The pack's pack.png (library copy first, else the world's), only if it really is a PNG.
pub fn icon(inst: &Instance, name: &str) -> Result<Vec<u8>> {
    let path = library_path(name).or_else(|_| path_of(inst, name))?;
    match read_top(&path, "pack.png", ICON_LIMIT) {
        Some(data) if data.starts_with(b"\x89PNG\r\n\x1a\n") => Ok(data),
        _ => Err(Error::NotFound(format!("{name} has no icon"))),
    }
}

/// Optional `"panel": {"title", "category", "requires"}` section of pack.mcmeta (ignored by Minecraft).
fn panel_field(meta: Option<&Value>, key: &str) -> String {
    meta.and_then(|m| m.get("panel"))
        .and_then(|p| p.get(key))
        .and_then(Value::as_str)
        .map(|s| s.trim().chars().take(60).collect())
        .unwrap_or_default()
}

/// Files of a pack with mtime and size, sorted by path: unchanged stamps mean unchanged content.
type Files = Vec<(PathBuf, Option<SystemTime>, u64)>;

fn files(path: &Path) -> Files {
    fn walk(dir: &Path, out: &mut Files) {
        let Ok(rd) = fs::read_dir(dir) else { return };
        for e in rd.flatten() {
            // Not fs::metadata(path): on a Docker Desktop mount that looks up every parent folder again
            match e.metadata() {
                Ok(m) if m.is_dir() => walk(&e.path(), out),
                Ok(m) if m.is_file() => out.push((e.path(), m.modified().ok(), m.len())),
                _ => {}
            }
        }
    }
    let mut out = vec![];
    match fs::metadata(path) {
        Ok(m) if m.is_file() => out.push((path.to_path_buf(), m.modified().ok(), m.len())),
        _ => walk(path, &mut out),
    }
    out.sort();
    out
}

fn size(files: &Files) -> u64 {
    files.iter().map(|f| f.2).sum()
}

/// Whether two packs differ. Two folders (or two zips) of different size do, without reading
/// anything; a folder and a zip are compared by the files in them.
fn differs(a: (&Path, &Files), b: (&Path, &Files)) -> bool {
    (a.0.is_dir() == b.0.is_dir() && size(a.1) != size(b.1)) || digest(a.0, a.1) != digest(b.0, b.1)
}

/// Last digest per pack path, valid while the pack's files keep their stamps.
static DIGESTS: LazyLock<Mutex<HashMap<PathBuf, (Files, String)>>> =
    LazyLock::new(Default::default);

fn digest(path: &Path, files: &Files) -> String {
    if let Some((_, d)) = lock(&DIGESTS).get(path).filter(|(f, _)| f == files) {
        return d.clone();
    }
    let parts = if path.is_dir() {
        parallel(files, |(p, _, _)| hash_file(&inner_name(path, p), fs::File::open(p).ok()?))
            .into_iter()
            .collect()
    } else {
        zip_parts(path)
    };
    // An unreadable file must not be remembered: it may be readable next time
    let Some(parts) = parts else {
        return String::new();
    };
    let mut h = Sha1::new();
    for part in parts {
        h.update(part);
    }
    let d = hex::encode(h.finalize());
    lock(&DIGESTS).insert(path.to_path_buf(), (files.clone(), d.clone()));
    d
}

/// Name of a folder pack's file as it is in a zip.
fn inner_name(pack: &Path, file: &Path) -> String {
    file.strip_prefix(pack).unwrap_or(file).to_string_lossy().replace('\\', "/")
}

/// Hash of one file of a pack with its name. Streams, so big packs never sit in RAM.
fn hash_file(name: &str, mut content: impl Read) -> Option<Vec<u8>> {
    let mut h = Sha1::new();
    h.update(name.as_bytes());
    h.update([0]);
    std::io::copy(&mut content, &mut h).ok()?;
    Some(h.finalize().to_vec())
}

/// `hash_file` of every file in a zip, in the order `files` gives them for the same folder.
fn zip_parts(path: &Path) -> Option<Vec<Vec<u8>>> {
    let mut zf = zip::ZipArchive::new(fs::File::open(path).ok()?).ok()?;
    let mut names: Vec<String> = zf.file_names().filter_map(|n| n.ok().map(|n| n.to_string())).collect();
    names.retain(|n| !n.ends_with('/'));
    names.sort_by(|a, b| Path::new(a).cmp(Path::new(b)));
    names.iter().map(|n| hash_file(n, zf.by_name(n).ok()?)).collect()
}

/// Map over `items` on up to 8 threads, keeping the order. Opening a file on a Docker Desktop mount
/// takes milliseconds of waiting, and packs have hundreds of small files.
fn parallel<T: Sync, R: Send>(items: &[T], f: impl Fn(&T) -> R + Sync) -> Vec<R> {
    let next = AtomicUsize::new(0);
    let mut out: Vec<(usize, R)> = std::thread::scope(|s| {
        let workers: Vec<_> = (0..items.len().min(8))
            .map(|_| {
                s.spawn(|| {
                    let mut part = vec![];
                    loop {
                        let i = next.fetch_add(1, Ordering::Relaxed);
                        let Some(item) = items.get(i) else {
                            return part;
                        };
                        part.push((i, f(item)));
                    }
                })
            })
            .collect();
        workers.into_iter().flat_map(|w| w.join().unwrap()).collect()
    });
    out.sort_by_key(|(i, _)| *i);
    out.into_iter().map(|(_, r)| r).collect()
}

fn entries(base: &Path) -> BTreeMap<String, PathBuf> {
    let Ok(rd) = fs::read_dir(base) else {
        return BTreeMap::new();
    };
    rd.flatten()
        .map(|e| e.path())
        .filter_map(|p| {
            let name = p.file_name()?.to_str()?.to_string();
            let zip = p.extension().is_some_and(|e| e.eq_ignore_ascii_case("zip"));
            // Also leaves out `.tmp`: a copy in progress
            ((p.is_dir() || zip) && validate_name(&name).is_ok()).then_some((name, p))
        })
        .collect()
}

/// The Enabled and Disabled string lists of level.dat (created if missing).
fn lists(root: &mut Compound) -> (&mut Vec<Tag>, &mut Vec<Tag>) {
    let packs = root.compound_mut("Data").compound_mut("DataPacks");
    for key in ["Enabled", "Disabled"] {
        let fix = match packs.get(key) {
            Some(Tag::List(t, items)) if *t == nbt::STRING || items.is_empty() => {
                // empty list stored with item type END
                (*t != nbt::STRING).then(|| Tag::List(nbt::STRING, vec![]))
            }
            _ => Some(Tag::List(nbt::STRING, vec![])),
        };
        if let Some(tag) = fix {
            packs.insert(key, tag);
        }
    }
    let mut en = None;
    let mut dis = None;
    for (k, v) in packs.0.iter_mut() {
        if let Tag::List(_, items) = v {
            match k.as_str() {
                "Enabled" => en = Some(items),
                "Disabled" => dis = Some(items),
                _ => {}
            }
        }
    }
    (en.unwrap(), dis.unwrap())
}

fn names_of(items: &[Tag]) -> BTreeSet<String> {
    items
        .iter()
        .filter_map(|t| {
            if let Tag::String(s) = t {
                Some(s.clone())
            } else {
                None
            }
        })
        .collect()
}

pub type PackState = (BTreeSet<String>, BTreeSet<String>);

/// (enabled ids, disabled ids) from level.dat, None if the world doesn't exist yet.
pub fn state(inst: &Instance) -> Result<Option<PackState>> {
    let path = world::level_dat(inst);
    if !path.exists() {
        return Ok(None);
    }
    let (_, mut root) = nbt::load(&path)?;
    let (en, dis) = lists(&mut root);
    Ok(Some((names_of(en), names_of(dis))))
}

/// Is this pack of the library on in the current world (as saved in level.dat)?
pub fn enabled(inst: &Instance, name: &str) -> bool {
    let id = file_id(&world_file(inst, name));
    matches!(state(inst), Ok(Some((on, _))) if on.contains(&id))
}

// Built-in packs that are always on (not experiments)
const BASE_PACKS: [&str; 2] = ["vanilla", "paper"];

/// Built-in feature packs (experiments) the current world has on; shown as a note only.
fn experiments(st: &Option<PackState>) -> Value {
    let enabled: Vec<&String> = match st {
        Some((en, _)) => en
            .iter()
            .filter(|i| !i.starts_with("file/") && !BASE_PACKS.contains(&i.as_str()))
            .collect(),
        None => vec![],
    };
    json!({"enabled": enabled})
}

/// Library and world packs merged. `status`: enabled / disabled / new (installed, enabled on next
/// start) / None (not installed in this world).
pub fn list_packs(inst: &Instance) -> Value {
    let st = state(inst).ok().flatten();
    let lib = library_entries();
    let in_world = world_entries(inst);
    let mut names: Vec<&String> = lib
        .keys()
        .chain(in_world.keys())
        .collect::<HashSet<_>>()
        .into_iter()
        .collect();
    names.sort_by_key(|n| n.to_lowercase());
    let mut packs = parallel(&names, |&name| {
        let (in_lib, installed) = (lib.get(name), in_world.get(name));
        let src = in_lib.or(installed).unwrap();
        let src_files = files(src);
        let meta = mcmeta(src);
        let status = if let Some(path) = installed {
            let pid = file_id(path);
            match &st {
                Some((en, dis)) if en.contains(&pid) || dis.contains(&pid) => {
                    json!(if en.contains(&pid) {
                        "enabled"
                    } else {
                        "disabled"
                    })
                }
                _ => json!("new"),
            }
        } else {
            Value::Null
        };
        let desc = meta
            .as_ref()
            .and_then(|m| m.get("pack"))
            .filter(|p| p.is_object())
            .map(|p| text(p.get("description").unwrap_or(&json!(""))))
            .unwrap_or_default();
        json!({
            "name": name,
            "in_library": lib.contains_key(name),
            "installed": in_world.contains_key(name),
            "status": status,
            // Library has a different version than the world: offer to update the world copy
            "outdated": match (in_lib, installed) {
                (Some(a), Some(b)) => differs((a, &src_files), (b, &files(b))),
                _ => false,
            },
            "valid": meta.is_some(),
            "title": panel_field(meta.as_ref(), "title"),
            "category": panel_field(meta.as_ref(), "category"),
            "requires": panel_field(meta.as_ref(), "requires"),
            "icon": has_icon(src),
            "description": desc.chars().take(300).collect::<String>(),
            "size_kb": (size(&src_files) as f64 / 1024.0).round() as u64,
        })
    });
    // `requires` names a folder pack; one that was uploaded as zip will do as well
    for p in &mut packs {
        let need = p["requires"].as_str().unwrap_or_default().to_string();
        let as_zip = format!("{need}.zip");
        if !names.contains(&&need) && names.contains(&&as_zip) {
            p["requires"] = json!(as_zip);
        }
    }
    json!({"world": st.is_some(), "packs": packs, "experiments": experiments(&st)})
}

/// On in this world, or will be on the next start.
fn is_on(p: &Value) -> bool {
    p["installed"] == json!(true) && p["status"] != json!("disabled")
}

/// `panel.requires` names a pack that must be on first: refuse switching a pack on without it.
pub fn check_switch_on(inst: &Instance, name: &str) -> Result<()> {
    let list = list_packs(inst);
    let packs = list["packs"].as_array().unwrap();
    let need = packs
        .iter()
        .find(|p| p["name"] == json!(name))
        .and_then(|p| p["requires"].as_str())
        .unwrap_or_default();
    let needed = packs.iter().find(|p| p["name"] == json!(need));
    if need.is_empty() || needed.is_some_and(is_on) {
        return Ok(());
    }
    let title = needed.and_then(|p| p["title"].as_str()).filter(|t| !t.is_empty());
    invalid!("Switch on first: {}", title.unwrap_or(need))
}

/// The packs that are on and need `name` (directly or through another pack), in the order to
/// switch them off: a pack always comes before the one it needs.
pub fn dependents(inst: &Instance, name: &str) -> Vec<String> {
    let list = list_packs(inst);
    let mut found = vec![name.to_string()];
    let mut i = 0;
    while i < found.len() {
        for p in list["packs"].as_array().unwrap() {
            let user = p["name"].as_str().unwrap_or_default().to_string();
            if p["requires"] == json!(found[i]) && is_on(p) && !found.contains(&user) {
                found.push(user);
            }
        }
        i += 1;
    }
    found.remove(0);
    found.reverse();
    found
}

/// The packs chosen for a new world must include the ones they require.
pub fn check_selection(inst: &Instance, names: &[String]) -> Result<()> {
    for p in list_packs(inst)["packs"].as_array().unwrap() {
        let field = |key: &str| p[key].as_str().unwrap_or_default().to_string();
        let (name, need) = (field("name"), field("requires"));
        if names.contains(&name) && !need.is_empty() && !names.contains(&need) {
            return invalid!("Data pack {name} needs {need}: select it too");
        }
    }
    Ok(())
}

// ---------- library ----------

/// Check an uploaded file is a data pack zip and move it into the library (replacing an older
/// version of the same name).
pub fn add_upload(name: &str, src: &Path) -> Result<PathBuf> {
    validate_name(name)?;
    if !name.to_lowercase().ends_with(".zip") {
        return invalid!("Upload a .zip file");
    }
    check_zip(src)?;
    let target = library().join(name);
    for dir in [name, &name[..name.len() - 4]] {
        if library().join(dir).is_dir() {
            return Err(Error::Exists(format!("A folder pack named {dir} is already in the library")));
        }
    }
    fs::create_dir_all(library())?;
    if fs::rename(src, &target).is_err() {
        fs::copy(src, &target)?;
        let _ = fs::remove_file(src);
    }
    Ok(target)
}

fn check_zip(path: &Path) -> Result<()> {
    let names: Vec<String> = match zip::ZipArchive::new(fs::File::open(path)?) {
        Ok(zf) => zf
            .file_names()
            .filter_map(|n| n.ok().map(|n| n.to_string()))
            .collect(),
        Err(_) => return invalid!("Not a valid zip file"),
    };
    if names.iter().any(|n| n == "pack.mcmeta") {
        if mcmeta(path).is_none() {
            return invalid!("pack.mcmeta is not valid JSON");
        }
        return Ok(());
    }
    if names.iter().any(|n| n.ends_with("/pack.mcmeta")) {
        return invalid!(
            "pack.mcmeta must be at the top of the zip (it is zipped one folder too deep)"
        );
    }
    invalid!("Not a data pack: pack.mcmeta is missing")
}

/// Copy a pack (zip or folder), replacing the target via a temporary name.
fn copy(src: &Path, target: &Path) -> Result<()> {
    let tmp = with_suffix(target, ".tmp");
    remove_path(&tmp)?;
    if let Some(parent) = target.parent() {
        fs::create_dir_all(parent)?;
    }
    if src.is_dir() {
        copy_tree(src, &tmp)?;
    } else {
        fs::copy(src, &tmp)?;
    }
    remove_path(target)?;
    fs::rename(&tmp, target)?;
    Ok(())
}

/// Zip a folder pack, replacing the target via a temporary name.
fn zip_folder(src: &Path, target: &Path) -> Result<()> {
    validate_name(&target.file_name().unwrap_or_default().to_string_lossy())?; // the suffix may make it too long
    let tmp = with_suffix(target, ".tmp");
    if let Some(parent) = target.parent() {
        fs::create_dir_all(parent)?;
    }
    let mut zw = zip::ZipWriter::new(fs::File::create(&tmp)?);
    // Chunks, so a big pack never sits in RAM
    for chunk in files(src).chunks(64) {
        for (file, data) in chunk.iter().zip(parallel(chunk, |f| fs::read(&f.0))) {
            zw.start_file(inner_name(src, &file.0), zip::write::SimpleFileOptions::default())?;
            zw.write_all(&data?)?;
        }
    }
    zw.finish()?.sync_all()?;
    remove_path(target)?;
    fs::rename(&tmp, target)?;
    Ok(())
}

/// Copy a pack that only exists in the world (e.g. from a restored backup) into the library.
pub fn adopt(inst: &Instance, name: &str) -> Result<()> {
    let path = path_of(inst, name)?;
    if library().join(name).is_dir() {
        return Err(Error::Exists(format!("Data pack {name} is already in the library")));
    }
    copy(&path, &library().join(name))
}

/// The packs that come with the panel (`datapacks/` next to `app/`) -> library: new ones are added,
/// changed ones replaced. The user's own packs have other names and stay. Returns the names copied.
pub fn sync_bundled(source: &Path) -> Vec<String> {
    let mut copied = vec![];
    for (name, src) in entries(source) {
        if mcmeta(&src).is_none() {
            continue; // tools/
        }
        let target = library().join(&name);
        if target.exists() && !differs((&src, &files(&src)), (&target, &files(&target))) {
            continue;
        }
        match copy(&src, &target) {
            Ok(()) => copied.push(name),
            Err(e) => warn!("data pack {name} not copied to the library: {e}"),
        }
    }
    copied
}

pub fn delete_from_library(name: &str) -> Result<()> {
    remove_path(&library_path(name)?)?;
    Ok(())
}

// ---------- world ----------

/// Copy the library version into the world (also updates an older installed copy).
pub fn install(inst: &Instance, name: &str) -> Result<()> {
    let (src, target) = (library_path(name)?, world_file(inst, name));
    if src.is_dir() && !target.is_dir() {
        return zip_folder(&src, &target);
    }
    copy(&src, &target)
}

/// Install the library version of every outdated pack in the world. Returns the updated names; an
/// error ends it, the packs before it stay updated.
pub fn update_all(inst: &Instance) -> (Vec<String>, Result<()>) {
    let mut done = vec![];
    for p in list_packs(inst)["packs"].as_array().unwrap() {
        if p["outdated"] == json!(true) {
            let name = p["name"].as_str().unwrap();
            if let Err(e) = install(inst, name) {
                return (done, Err(e));
            }
            done.push(name.to_string());
        }
    }
    (done, Ok(()))
}

/// Before a start: turn the world's folder packs into zips (worlds and backups from before, or packs
/// put there by hand), keeping their place in level.dat's lists. Returns how many were converted.
pub fn zip_folders(inst: &Instance) -> Result<usize> {
    let mut done = 0;
    for (name, path) in entries(&folder(inst)) {
        let target = with_suffix(&path, ".zip");
        if !path.is_dir() || mcmeta(&path).is_none() || validate_name(&format!("{name}.zip")).is_err() {
            continue;
        }
        if !target.exists() {
            zip_folder(&path, &target)?;
        } else if differs((&path, &files(&path)), (&target, &files(&target))) {
            continue; // another pack; the same one is left from a conversion that was cut off
        }
        rename_id(inst, &format!("file/{name}"), &file_id(&target))?;
        remove_path(&path)?;
        done += 1;
    }
    Ok(done)
}

fn rename_id(inst: &Instance, old: &str, new: &str) -> Result<()> {
    let dat = world::level_dat(inst);
    if !dat.exists() {
        return Ok(());
    }
    let (root_name, mut root) = nbt::load(&dat)?;
    let (en, dis) = lists(&mut root);
    let is = |t: &Tag, id: &str| matches!(t, Tag::String(s) if s == id);
    if !en.iter().chain(dis.iter()).any(|t| is(t, old)) {
        return Ok(());
    }
    for list in [en, dis] {
        list.retain(|t| !is(t, new)); // left from an earlier pack of that name
        for t in list.iter_mut().filter(|t| is(t, old)) {
            *t = Tag::String(new.to_string());
        }
    }
    nbt::save(&dat, &root_name, &root)?;
    Ok(())
}

pub fn uninstall(inst: &Instance, name: &str) -> Result<()> {
    remove_path(&path_of(inst, name)?)?;
    Ok(())
}

/// Before the old world is removed: copy packs that only exist in the world into the library, so
/// the selected ones can be installed into the new world. Returns the names that are available.
pub fn prepare_new_world(inst: &Instance, names: &[String]) -> Result<Vec<String>> {
    let lib = library_entries();
    let in_world = world_entries(inst);
    for name in names {
        if !lib.contains_key(name) && in_world.contains_key(name) {
            adopt(inst, name)?;
        }
    }
    Ok(names
        .iter()
        .filter(|n| library().join(n).exists())
        .cloned()
        .collect())
}

pub fn install_many(inst: &Instance, names: &[String]) -> Result<()> {
    for name in names {
        install(inst, name)?;
    }
    Ok(())
}

/// Edit level.dat while the server is stopped. Returns a message for the log.
pub fn set_enabled_offline(inst: &Instance, name: &str, enabled: bool) -> Result<String> {
    path_of(inst, name)?;
    let pid = pack_id(inst, name);
    let dat = world::level_dat(inst);
    if !dat.exists() {
        if enabled {
            return Ok(format!(
                "Data pack {name} will be enabled when the world is created."
            ));
        }
        return invalid!("The world doesn't exist yet: start the server once, then disable packs");
    }
    let (root_name, mut root) = nbt::load(&dat)?;
    {
        let (en, dis) = lists(&mut root);
        let is_pid = |t: &Tag| matches!(t, Tag::String(s) if *s == pid);
        en.retain(|t| !is_pid(t));
        dis.retain(|t| !is_pid(t));
        // end of Enabled = highest priority, like /datapack enable
        if enabled {
            en.push(Tag::String(pid.clone()))
        } else {
            dis.push(Tag::String(pid.clone()))
        }
    }
    nbt::save(&dat, &root_name, &root)?;
    Ok(format!(
        "Data pack {name} {} (applies on next start).",
        if enabled { "enabled" } else { "disabled" }
    ))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn pack_zip(path: &Path, mcmeta: Option<&str>) {
        let mut zw = zip::ZipWriter::new(fs::File::create(path).unwrap());
        let o = zip::write::SimpleFileOptions::default();
        if let Some(m) = mcmeta {
            zw.start_file("pack.mcmeta", o).unwrap();
            zw.write_all(m.as_bytes()).unwrap();
        }
        zw.start_file("data/x/function/a.mcfunction", o).unwrap();
        zw.write_all(b"say hi").unwrap();
        zw.finish().unwrap();
    }

    #[test]
    fn differs_same_size_different_content() {
        let dir = tempfile::tempdir().unwrap();
        let (a, b, c) = (dir.path().join("a"), dir.path().join("b"), dir.path().join("c"));
        for (p, text) in [(&a, "aaaa"), (&b, "bbbb"), (&c, "aaaa")] {
            fs::create_dir_all(p.join("data")).unwrap();
            fs::write(p.join("data/f.mcfunction"), text).unwrap();
        }
        let differs = |a: &Path, b: &Path| super::differs((a, &files(a)), (b, &files(b)));
        assert!(differs(&a, &b), "same size, different bytes");
        assert!(!differs(&a, &c), "identical packs");
        fs::write(c.join("data/f.mcfunction"), "aaab").unwrap();
        // Set, not waited for: the clock of some file systems is coarse
        let f = fs::File::options().write(true).open(c.join("data/f.mcfunction")).unwrap();
        f.set_modified(SystemTime::now() + std::time::Duration::from_secs(5)).unwrap();
        assert!(differs(&a, &c), "edited after its digest was remembered");
        let zip = dir.path().join("z.zip");
        pack_zip(&zip, None);
        assert!(differs(&zip, &a));
        fs::write(a.join("data.txt"), "sorts differently as text than as path").unwrap();
        zip_folder(&a, &zip).unwrap();
        assert!(!differs(&zip, &a), "same files, one zipped");
    }

    fn level_dat(inst: &Instance) {
        let p = world::level_dat(inst);
        fs::create_dir_all(p.parent().unwrap()).unwrap();
        let packs = Compound(vec![
            (
                "Enabled".into(),
                Tag::List(
                    nbt::STRING,
                    vec![
                        Tag::String("vanilla".into()),
                        Tag::String("minecraft_bundle".into()),
                    ],
                ),
            ),
            ("Disabled".into(), Tag::List(nbt::END, vec![])),
        ]);
        let data = Compound(vec![("DataPacks".into(), Tag::Compound(packs))]);
        nbt::save(
            &p,
            "",
            &Compound(vec![("Data".into(), Tag::Compound(data))]),
        )
        .unwrap();
    }

    #[test]
    fn upload_install_toggle() {
        let _t = crate::testutil::data_dir();
        let inst = Instance::main();
        let up = cfg().data_dir.join("up");
        pack_zip(
            &up,
            Some(r#"{"pack": {"pack_format": 61, "description": [{"text": "Hello "}, "world"]}}"#),
        );
        add_upload("tools.zip", &up).unwrap();
        let l = list_packs(&inst);
        assert_eq!(l["world"], json!(false));
        assert_eq!(l["packs"][0]["status"], Value::Null);
        assert_eq!(l["packs"][0]["description"], json!("Hello world"));

        install(&inst, "tools.zip").unwrap();
        assert_eq!(list_packs(&inst)["packs"][0]["status"], json!("new"));
        level_dat(&inst);
        let l = list_packs(&inst);
        assert_eq!(l["packs"][0]["status"], json!("new"));
        assert_eq!(l["experiments"]["enabled"], json!(["minecraft_bundle"]));

        set_enabled_offline(&inst, "tools.zip", false).unwrap();
        assert_eq!(list_packs(&inst)["packs"][0]["status"], json!("disabled"));
        set_enabled_offline(&inst, "tools.zip", true).unwrap();
        let st = state(&inst).unwrap().unwrap();
        assert!(st.0.contains("file/tools.zip") && !st.1.contains("file/tools.zip"));
        assert_eq!(list_packs(&inst)["packs"][0]["outdated"], json!(false));

        pack_zip(&up, Some(r#"{"pack": {"description": "v2"}}"#));
        add_upload("tools.zip", &up).unwrap();
        assert_eq!(list_packs(&inst)["packs"][0]["outdated"], json!(true));

        uninstall(&inst, "tools.zip").unwrap();
        delete_from_library("tools.zip").unwrap();
        assert_eq!(list_packs(&inst)["packs"], json!([]));
    }

    #[test]
    fn bad_uploads_and_names() {
        let _t = crate::testutil::data_dir();
        let up = cfg().data_dir.join("up");
        pack_zip(&up, None);
        assert!(add_upload("x.zip", &up).is_err());
        pack_zip(&up, Some("{not json"));
        assert!(add_upload("x.zip", &up).is_err());
        fs::write(&up, b"nope").unwrap();
        assert!(add_upload("x.zip", &up).is_err());
        assert!(validate_name("a\"b").is_err());
        assert!(validate_name("../x").is_err());
        assert!(validate_name(".hidden").is_err());
        assert!(validate_name("My Pack (v2).zip").is_ok());
    }

    #[test]
    fn folder_packs_and_adopt() {
        let _t = crate::testutil::data_dir();
        let inst = Instance::main();
        let p = folder(&inst).join("mypack");
        fs::create_dir_all(p.join("data")).unwrap();
        fs::write(
            p.join("pack.mcmeta"),
            r#"{"pack": {"description": "mine"}}"#,
        )
        .unwrap();
        let l = list_packs(&inst);
        assert_eq!(l["packs"][0]["in_library"], json!(false));
        assert_eq!(
            prepare_new_world(&inst, &["mypack".into(), "gone".into()]).unwrap(),
            vec!["mypack"]
        );
        assert!(library().join("mypack/pack.mcmeta").is_file());
    }

    #[test]
    fn required_pack() {
        let _t = crate::testutil::data_dir();
        let inst = Instance::main();
        for (name, panel) in [
            ("run", r#"{"title": "Run"}"#),
            ("extra", r#"{"requires": "run"}"#),
            ("more", r#"{"requires": "extra"}"#),
        ] {
            let p = library().join(name);
            fs::create_dir_all(&p).unwrap();
            fs::write(p.join("pack.mcmeta"), format!(r#"{{"pack": {{}}, "panel": {panel}}}"#)).unwrap();
        }
        let ok = |name: &str| check_switch_on(&inst, name).is_ok();
        assert!(ok("run") && !ok("extra"));
        level_dat(&inst);
        install(&inst, "run").unwrap();
        assert!(ok("extra"));
        assert!(dependents(&inst, "run").is_empty(), "not installed");
        set_enabled_offline(&inst, "run", false).unwrap();
        assert!(!ok("extra"), "installed but off is not enough");
        set_enabled_offline(&inst, "run", true).unwrap();
        install(&inst, "extra").unwrap();
        install(&inst, "more").unwrap();
        assert_eq!(dependents(&inst, "run"), ["more", "extra"]);
        assert_eq!(dependents(&inst, "extra"), ["more"]);
        set_enabled_offline(&inst, "more", false).unwrap();
        assert_eq!(dependents(&inst, "run"), ["extra"], "already off");

        assert!(check_selection(&inst, &["extra".into()]).is_err());
        assert!(check_selection(&inst, &["extra".into(), "run".into()]).is_ok());
    }

    fn folder_pack(path: &Path, panel: &str) {
        fs::create_dir_all(path.join("data/x")).unwrap();
        fs::write(path.join("pack.mcmeta"), format!(r#"{{"pack": {{}}, "panel": {panel}}}"#)).unwrap();
        fs::write(path.join("data/x/a.txt"), "a").unwrap();
    }

    #[test]
    fn folder_packs_are_zipped_in_the_world() {
        let _t = crate::testutil::data_dir();
        let inst = Instance::main();
        folder_pack(&library().join("run"), "{}");
        level_dat(&inst);
        install(&inst, "run").unwrap();
        assert!(folder(&inst).join("run.zip").is_file() && !folder(&inst).join("run").exists());
        assert_eq!(pack_id(&inst, "run"), "file/run.zip");
        set_enabled_offline(&inst, "run", false).unwrap();
        let l = list_packs(&inst);
        assert_eq!(l["packs"].as_array().unwrap().len(), 1);
        let p = &l["packs"][0];
        assert_eq!((p["name"].as_str(), p["status"].as_str()), (Some("run"), Some("disabled")));
        assert_eq!(p["outdated"], json!(false));
        fs::write(library().join("run/data/x/a.txt"), "changed").unwrap();
        assert_eq!(list_packs(&inst)["packs"][0]["outdated"], json!(true));
        install(&inst, "run").unwrap();
        assert_eq!(list_packs(&inst)["packs"][0]["outdated"], json!(false));

        let up = cfg().data_dir.join("up");
        pack_zip(&up, Some(r#"{"pack": {}}"#));
        assert!(add_upload("run.zip", &up).is_err(), "would be the same file in the world");
        assert!(adopt(&inst, "run").is_err());

        // Gone from the library: a zip like any other, and still what `requires: run` means
        delete_from_library("run").unwrap();
        folder_pack(&library().join("extra"), r#"{"requires": "run"}"#);
        set_enabled_offline(&inst, "run.zip", true).unwrap();
        assert!(check_switch_on(&inst, "extra").is_ok());
        install(&inst, "extra").unwrap();
        assert_eq!(dependents(&inst, "run.zip"), ["extra"]);
        assert!(check_selection(&inst, &["extra".into(), "run.zip".into()]).is_ok());
        uninstall(&inst, "extra").unwrap();
        assert!(!folder(&inst).join("extra.zip").exists());
    }

    #[test]
    fn bundled_packs_reach_the_library() {
        let _t = crate::testutil::data_dir();
        let dir = tempfile::tempdir().unwrap();
        let src = dir.path();
        folder_pack(&src.join("run"), "{}");
        folder_pack(&src.join("hunt"), "{}");
        fs::create_dir_all(src.join("tools")).unwrap();
        folder_pack(&library().join("run"), "{}");
        folder_pack(&library().join("mine"), "{}");
        fs::write(library().join("run/old.txt"), "gone after the update").unwrap();
        assert_eq!(sync_bundled(src), ["hunt", "run"]);
        assert!(!library().join("run/old.txt").exists() && !library().join("tools").exists());
        assert!(library().join("mine/pack.mcmeta").is_file());
        assert!(sync_bundled(src).is_empty(), "nothing changed");
        assert!(sync_bundled(&src.join("missing")).is_empty());
    }

    #[test]
    fn update_all_only_touches_outdated_packs() {
        let _t = crate::testutil::data_dir();
        let inst = Instance::main();
        level_dat(&inst);
        for name in ["a", "b", "same", "library_only"] {
            folder_pack(&library().join(name), "{}");
        }
        for name in ["a", "b", "same"] {
            install(&inst, name).unwrap();
        }
        for name in ["a", "b", "library_only"] {
            fs::write(library().join(name).join("data/x/a.txt"), "changed").unwrap();
        }
        let (done, result) = update_all(&inst);
        assert!(result.is_ok());
        assert_eq!(done, ["a", "b"]);
        assert!(!folder(&inst).join("library_only.zip").exists());
        assert!(update_all(&inst).0.is_empty(), "nothing left to update");
    }

    #[test]
    fn old_folders_become_zips() {
        let _t = crate::testutil::data_dir();
        let inst = Instance::main();
        level_dat(&inst);
        let world = folder(&inst);
        for name in ["a", "b", "off", "two"] {
            folder_pack(&world.join(name), "{}");
        }
        for name in ["a", "b", "two"] {
            set_enabled_offline(&inst, name, true).unwrap();
        }
        set_enabled_offline(&inst, "off", false).unwrap();
        fs::create_dir_all(world.join("notes")).unwrap(); // no pack
        pack_zip(&world.join("two.zip"), Some(r#"{"pack": {}}"#)); // another pack
        zip_folder(&world.join("b"), &world.join("b.zip")).unwrap(); // conversion cut off

        assert_eq!(zip_folders(&inst).unwrap(), 3);
        assert_eq!(zip_folders(&inst).unwrap(), 0);
        assert!(world.join("notes").is_dir() && world.join("two").is_dir());
        assert!(!world.join("a").exists() && !world.join("b").exists());
        let (_, mut root) = nbt::load(&world::level_dat(&inst)).unwrap();
        let (en, dis) = lists(&mut root);
        let ids = |l: &[Tag]| -> Vec<String> {
            l.iter().map(|t| if let Tag::String(s) = t { s.clone() } else { String::new() }).collect()
        };
        assert_eq!(ids(en)[2..], ["file/a.zip", "file/b.zip", "file/two"], "order kept");
        assert_eq!(ids(dis), ["file/off.zip"]);
        assert_eq!(read_top(&world.join("a.zip"), "data/x/a.txt", 9).unwrap(), b"a");
    }

    #[test]
    fn title_category_icon() {
        let _t = crate::testutil::data_dir();
        let inst = Instance::main();
        let p = library().join("nice");
        fs::create_dir_all(p.join("data")).unwrap();
        fs::write(
            p.join("pack.mcmeta"),
            r#"{"pack": {"description": "d"}, "panel": {"title": " Nice Pack ", "category": "Komfort"}}"#,
        )
        .unwrap();
        assert!(icon(&inst, "nice").is_err(), "no pack.png yet");
        fs::write(p.join("pack.png"), b"not a png").unwrap();
        assert!(icon(&inst, "nice").is_err(), "only real PNGs");
        fs::write(p.join("pack.png"), b"\x89PNG\r\n\x1a\nrest").unwrap();
        assert!(icon(&inst, "nice").unwrap().starts_with(b"\x89PNG"));
        assert!(icon(&inst, "../nice").is_err());
        pack_zip(&library().join("plain.zip"), Some(r#"{"pack": {"description": "z"}}"#));
        let l = list_packs(&inst);
        let nice = &l["packs"][0];
        assert_eq!(nice["title"], json!("Nice Pack"));
        assert_eq!(nice["category"], json!("Komfort"));
        assert_eq!(nice["icon"], json!(true));
        let plain = &l["packs"][1];
        assert_eq!((plain["title"].as_str(), plain["icon"].as_bool()), (Some(""), Some(false)));
    }
}
