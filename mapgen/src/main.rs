//! mapgen: renders Minecraft worlds (any server type) into map-item style web map tiles.
//!
//! Usage:
//!   mapgen render --world <world dir> --out <output dir> [--extra <dir>]... [--threads N] [--force]
//!                 [--client <minecraft client jar>] [--cave-reach N] [--all-caves]
//!
//! 3D: caves are shown up to `--cave-reach` columns (default 32) from where they open to the sky;
//! `--all-caves` also writes stacks with every cave (`c/`, used by the viewer's height slice).
//! Incremental: only region files changed since the last run are rendered again (and with textures
//! the neighbours of a border whose chunks changed: their 3D stacks look 2 chunks across it).
//! With `--client` (or tables from an earlier run) the map uses the real block textures/colours.
//! Prints a one-line JSON summary to stdout.

mod assets;
mod chunk;
mod colors;
mod level;
mod region;
mod render;
mod tiles;

use std::collections::{BTreeMap, BTreeSet, HashSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::sync::Mutex;
use std::time::{Instant, SystemTime, UNIX_EPOCH};

use rayon::prelude::*;
use serde::{Deserialize, Serialize};

/// Never more zoom-out levels than this (1 pixel = 2^8 = 256 blocks at the furthest)
const MAX_LEVELS: u32 = 8;

struct Args {
    world: PathBuf,
    extra: Vec<PathBuf>,
    out: PathBuf,
    client: Option<PathBuf>,
    threads: usize,
    force: bool,
    cave_reach: u16,
    all_caves: bool,
}

fn parse_args() -> Result<Args, String> {
    let mut it = std::env::args().skip(1);
    if it.next().as_deref() != Some("render") {
        return Err("usage: mapgen render --world <dir> --out <dir> [--extra <dir>]... [--threads N] [--force] [--client <jar>] [--cave-reach N] [--all-caves]".into());
    }
    let (mut world, mut out, mut extra, mut threads, mut force, mut client) = (None, None, vec![], 2, false, None);
    let mut cave_reach = 32u16;
    let mut all_caves = false;
    while let Some(a) = it.next() {
        match a.as_str() {
            "--world" => world = it.next().map(PathBuf::from),
            "--out" => out = it.next().map(PathBuf::from),
            "--extra" => extra.extend(it.next().map(PathBuf::from)),
            "--threads" => threads = it.next().and_then(|t| t.parse().ok()).ok_or("--threads needs a number")?,
            "--force" => force = true,
            "--client" => client = it.next().map(PathBuf::from),
            "--cave-reach" => cave_reach = it.next().and_then(|t| t.parse().ok()).ok_or("--cave-reach needs a number")?,
            "--all-caves" => all_caves = true,
            other => return Err(format!("unknown argument {other}")),
        }
    }
    Ok(Args {
        world: world.ok_or("--world is required")?,
        out: out.ok_or("--out is required")?,
        extra,
        client,
        threads: threads.max(1),
        force,
        cave_reach,
        all_caves,
    })
}

struct Dimension {
    id: String,
    slug: String,
    region_dir: PathBuf,
    /// Nether-like: start below the roof
    ceiling: Option<i32>,
}

fn dimension(id: &str, region_dir: PathBuf) -> Dimension {
    let slug = id.strip_prefix("minecraft:").unwrap_or(id).replace([':', '/', '\\'], "_");
    let ceiling = (id == "minecraft:the_nether").then_some(127);
    Dimension { id: id.to_string(), slug, region_dir, ceiling }
}

/// All dimensions with region files: 26.x `dimensions/<ns>/<name>/region`, the classic layout
/// (`region`, `DIM-1`, `DIM1`) and old Paper/Spigot sibling folders passed via --extra.
fn discover(world: &Path, extra: &[PathBuf]) -> Vec<Dimension> {
    let mut found: BTreeMap<String, PathBuf> = BTreeMap::new();
    if let Ok(namespaces) = fs::read_dir(world.join("dimensions")) {
        for ns in namespaces.flatten() {
            let Ok(names) = fs::read_dir(ns.path()) else { continue };
            for name in names.flatten() {
                let region = name.path().join("region");
                if region.is_dir() {
                    let id = format!("{}:{}", ns.file_name().to_string_lossy(), name.file_name().to_string_lossy());
                    found.entry(id).or_insert(region);
                }
            }
        }
    }
    let classic = [("minecraft:overworld", "region"), ("minecraft:the_nether", "DIM-1/region"), ("minecraft:the_end", "DIM1/region")];
    for base in std::iter::once(world).chain(extra.iter().map(PathBuf::as_path)) {
        for (id, rel) in classic {
            let dir = base.join(rel);
            if dir.is_dir() {
                found.entry(id.to_string()).or_insert(dir);
            }
        }
    }
    found.into_iter().map(|(id, dir)| dimension(&id, dir)).collect()
}

#[derive(Serialize, Deserialize, Default)]
struct State {
    /// "x,z" -> modification time (ns) of the region file at the last render
    regions: BTreeMap<String, u128>,
    /// "x,z" -> `region::border_stamps` at the last render
    #[serde(default)]
    borders: BTreeMap<String, [u64; 4]>,
    levels: u32,
    /// texture tables the tiles were made with ("" = map-item colours); a change re-renders all
    #[serde(default)]
    assets: String,
    /// what the 3D stacks show (stack format, cave reach); a change re-renders all
    #[serde(default)]
    visibility: String,
}

fn mtime_ns(path: &Path) -> u128 {
    fs::metadata(path)
        .and_then(|m| m.modified())
        .ok()
        .and_then(|t| t.duration_since(UNIX_EPOCH).ok())
        .map_or(0, |d| d.as_nanos())
}

fn key(x: i32, z: i32) -> String {
    format!("{x},{z}")
}

fn parse_key(k: &str) -> Option<(i32, i32)> {
    let (x, z) = k.split_once(',')?;
    Some((x.parse().ok()?, z.parse().ok()?))
}

/// Zoom-out levels needed so the whole world fits into a few tiles.
fn levels_for(regions: &BTreeSet<(i32, i32)>) -> u32 {
    let (Some(min_x), Some(max_x)) = (regions.iter().map(|r| r.0).min(), regions.iter().map(|r| r.0).max()) else { return 0 };
    let min_z = regions.iter().map(|r| r.1).min().unwrap_or(0);
    let max_z = regions.iter().map(|r| r.1).max().unwrap_or(0);
    let span = (max_x - min_x + 1).max(max_z - min_z + 1) as u32;
    (u32::BITS - span.saturating_sub(1).leading_zeros()).clamp(1, MAX_LEVELS)
}

#[derive(Serialize)]
struct DimSummary {
    id: String,
    slug: String,
    rendered: usize,
    removed: usize,
    unchanged: usize,
    chunks: usize,
    errors: Vec<String>,
    levels: u32,
    bounds: Option<[i32; 4]>,
}

/// `progress.json` ({done, total} regions) for the viewer's loading screen, only while there is no
/// map to show yet.
struct Progress {
    path: PathBuf,
    total: usize,
    done: Mutex<usize>,
}

impl Progress {
    fn start(out: &Path, dims: &[Dimension]) -> Option<Progress> {
        let maps = fs::read(out.join("maps.json")).ok().and_then(|b| serde_json::from_slice::<serde_json::Value>(&b).ok());
        if maps.is_some_and(|m| m["dimensions"].as_array().is_some_and(|d| !d.is_empty())) {
            return None;
        }
        let total = dims.iter().map(|d| region_files(d).len()).sum();
        let progress = Progress { path: out.join("progress.json"), total, done: Mutex::new(0) };
        progress.write(0);
        Some(progress)
    }

    fn write(&self, done: usize) {
        let _ = tiles::write_bytes(&self.path, serde_json::json!({ "done": done, "total": self.total }).to_string().as_bytes());
    }

    fn step(&self) {
        // written under the lock, so the number never goes back
        let mut done = self.done.lock().unwrap_or_else(|e| e.into_inner());
        *done += 1;
        self.write(*done);
    }
}

/// The dimension's region files that hold more than the header: path + modification time.
fn region_files(dim: &Dimension) -> BTreeMap<(i32, i32), (PathBuf, u128)> {
    let mut files = BTreeMap::new();
    if let Ok(entries) = fs::read_dir(&dim.region_dir) {
        for e in entries.flatten() {
            let name = e.file_name();
            if let Some((x, z)) = region::coords_from_name(&name.to_string_lossy()) {
                if e.metadata().map(|m| m.len() > 8192).unwrap_or(false) {
                    files.insert((x, z), (e.path(), mtime_ns(&e.path())));
                }
            }
        }
    }
    files
}

fn process(
    dim: &Dimension,
    out: &Path,
    force: bool,
    assets: Option<&assets::Assets>,
    vis: &render::Visibility,
    progress: Option<&Progress>,
) -> DimSummary {
    let dim_dir = out.join(&dim.slug);
    let state_path = dim_dir.join("state.json");
    let old: State = fs::read(&state_path).ok().and_then(|b| serde_json::from_slice(&b).ok()).unwrap_or_default();
    let assets_stamp = assets.map_or(String::new(), |a| a.stamp().to_string());
    let vis_stamp = format!("{}.{}:{}{}", render::VOXEL_FORMAT, render::VOXEL_RULES, vis.reach, if vis.all_caves { ":all" } else { "" });
    let force = force || old.assets != assets_stamp || (assets.is_some() && old.visibility != vis_stamp);

    let current = region_files(dim);

    let mut dirty: BTreeSet<(i32, i32)> = current
        .iter()
        // (regions without generated chunks have no tile, so a missing tile is no reason to re-render;
        //  use --force after deleting tiles by hand)
        .filter(|&(&(x, z), (_, mtime))| force || old.regions.get(&key(x, z)) != Some(mtime))
        .map(|(&c, _)| c)
        .collect();
    let removed: Vec<(i32, i32)> = old
        .regions
        .keys()
        .filter_map(|k| parse_key(k))
        .filter(|c| !current.contains_key(c))
        .collect();

    // The 3D stacks also depend on the outer chunks of the neighbours: redo a region when those changed
    let borders: BTreeMap<String, [u64; 4]> = current
        .iter()
        .filter_map(|(&(x, z), (path, _))| Some((key(x, z), region::border_stamps(path, render::PAD_CHUNKS)?)))
        .collect();
    if assets.is_some() {
        let touched: Vec<(i32, i32)> = dirty
            .iter()
            .chain(&removed)
            .flat_map(|&(x, z)| {
                let (old, new) = (old.borders.get(&key(x, z)), borders.get(&key(x, z)));
                (0..4)
                    .filter(move |&i| old.is_none() || old.map(|b| b[i]) != new.map(|b| b[i]))
                    .map(move |i| (x + region::SIDES[i].0, z + region::SIDES[i].1))
            })
            .filter(|c| current.contains_key(c))
            .collect();
        dirty.extend(touched);
    }

    // Render changed regions in parallel
    let results: Vec<(i32, i32, Result<usize, String>)> = dirty
        .par_iter()
        .map(|&(x, z)| {
            let (path, _) = &current[&(x, z)];
            let res = render::render_region(path, x, z, dim.ceiling, assets, vis)
                .and_then(|img| {
                    if img.chunks == 0 {
                        let _ = fs::remove_file(tiles::tile_path(&dim_dir, 0, x, z));
                        let _ = fs::remove_file(tiles::height_path(&dim_dir, x, z));
                        let _ = fs::remove_file(tiles::block_path(&dim_dir, x, z));
                        let _ = fs::remove_file(tiles::plant_path(&dim_dir, x, z));
                        let _ = fs::remove_file(tiles::voxel_path(&dim_dir, x, z));
                        let _ = fs::remove_file(tiles::cave_path(&dim_dir, x, z));
                        let _ = fs::remove_file(tiles::head_path(&dim_dir, x, z));
                        let _ = fs::remove_file(tiles::decor_path(&dim_dir, x, z));
                        return Ok(0);
                    }
                    tiles::write_rgba(&tiles::tile_path(&dim_dir, 0, x, z), &img.rgba)?;
                    tiles::write_heights(&tiles::height_path(&dim_dir, x, z), &img.heights)?;
                    match &img.blocks {
                        Some(b) => tiles::write_rgba(&tiles::block_path(&dim_dir, x, z), b)?,
                        None => {
                            let _ = fs::remove_file(tiles::block_path(&dim_dir, x, z));
                        }
                    }
                    match &img.plants {
                        Some(p) => tiles::write_rgba(&tiles::plant_path(&dim_dir, x, z), p)?,
                        None => {
                            let _ = fs::remove_file(tiles::plant_path(&dim_dir, x, z));
                        }
                    }
                    match &img.voxels {
                        Some(v) => tiles::write_bytes(&tiles::voxel_path(&dim_dir, x, z), v)?,
                        None => {
                            let _ = fs::remove_file(tiles::voxel_path(&dim_dir, x, z));
                        }
                    }
                    match &img.caves {
                        Some(c) => tiles::write_bytes(&tiles::cave_path(&dim_dir, x, z), c)?,
                        None => {
                            let _ = fs::remove_file(tiles::cave_path(&dim_dir, x, z));
                        }
                    }
                    if img.heads.is_empty() {
                        let _ = fs::remove_file(tiles::head_path(&dim_dir, x, z));
                    } else {
                        tiles::write_bytes(&tiles::head_path(&dim_dir, x, z), &serde_json::to_vec(&img.heads).unwrap_or_default())?;
                    }
                    if img.decor.is_empty() {
                        let _ = fs::remove_file(tiles::decor_path(&dim_dir, x, z));
                    } else {
                        tiles::write_bytes(&tiles::decor_path(&dim_dir, x, z), &serde_json::to_vec(&img.decor).unwrap_or_default())?;
                    }
                    Ok(img.chunks)
                })
                .map_err(|e| format!("r.{x}.{z}.mca: {e}"));
            if let Some(p) = progress {
                p.step();
            }
            (x, z, res)
        })
        .collect();

    for &(x, z) in &removed {
        let _ = fs::remove_file(tiles::tile_path(&dim_dir, 0, x, z));
        let _ = fs::remove_file(tiles::height_path(&dim_dir, x, z));
        let _ = fs::remove_file(tiles::block_path(&dim_dir, x, z));
        let _ = fs::remove_file(tiles::plant_path(&dim_dir, x, z));
        let _ = fs::remove_file(tiles::voxel_path(&dim_dir, x, z));
        let _ = fs::remove_file(tiles::cave_path(&dim_dir, x, z));
        let _ = fs::remove_file(tiles::head_path(&dim_dir, x, z));
        let _ = fs::remove_file(tiles::decor_path(&dim_dir, x, z));
    }

    // The top chunk row of the region south of a changed one is shaded against it: patch it
    let edges: Vec<(i32, i32)> = dirty
        .iter()
        .chain(removed.iter())
        .map(|&(x, z)| (x, z + 1))
        .filter(|c| !dirty.contains(c) && current.contains_key(c))
        .filter(|&(x, z)| tiles::tile_path(&dim_dir, 0, x, z).exists())
        .collect::<BTreeSet<_>>()
        .into_iter()
        .collect();
    let patched: Vec<(i32, i32)> = edges
        .par_iter()
        .filter_map(|&(x, z)| {
            let tile = tiles::tile_path(&dim_dir, 0, x, z);
            let hpath = tiles::height_path(&dim_dir, x, z);
            let mut rgba = tiles::read_rgba(&tile)?;
            let mut heights = tiles::read_heights(&hpath)?;
            render::patch_north_edge(&current[&(x, z)].0, x, z, dim.ceiling, &mut rgba, &mut heights, assets).ok()?;
            tiles::write_rgba(&tile, &rgba).ok()?;
            tiles::write_heights(&hpath, &heights).ok()?;
            Some((x, z))
        })
        .collect();

    let mut errors = vec![];
    let mut chunks = 0;
    let mut new_state = State { regions: BTreeMap::new(), borders, levels: 0, assets: assets_stamp, visibility: vis_stamp };
    let mut failed = HashSet::new();
    for (x, z, res) in &results {
        match res {
            Ok(n) => chunks += n,
            Err(e) => {
                errors.push(e.clone());
                failed.insert((*x, *z));
            }
        }
    }
    for (&(x, z), (_, mtime)) in &current {
        if !failed.contains(&(x, z)) {
            new_state.regions.insert(key(x, z), *mtime);
        }
    }

    // Regions with a tile (= at least one generated chunk) define the map
    let present: BTreeSet<(i32, i32)> = current
        .keys()
        .copied()
        .filter(|&(x, z)| tiles::tile_path(&dim_dir, 0, x, z).exists())
        .collect();
    let levels = levels_for(&present);
    new_state.levels = levels;

    // Zoom-out levels: rebuild parents of changed tiles; new levels completely
    let mut changed: BTreeSet<(i32, i32)> = dirty.iter().chain(removed.iter()).chain(patched.iter()).copied().collect();
    let mut all = present.clone();
    for level in 1..=levels {
        let zoom = -(level as i32);
        let parents = |set: &BTreeSet<(i32, i32)>| -> BTreeSet<(i32, i32)> {
            set.iter().map(|&(x, z)| (x.div_euclid(2), z.div_euclid(2))).collect()
        };
        all = parents(&all);
        changed = if level > old.levels || force { all.clone() } else { parents(&changed) };
        changed.par_iter().for_each(|&(x, z)| {
            let child = |dx: i32, dz: i32| tiles::read_rgba(&tiles::tile_path(&dim_dir, zoom + 1, 2 * x + dx, 2 * z + dz));
            let path = tiles::tile_path(&dim_dir, zoom, x, z);
            match tiles::downscale([child(0, 0), child(1, 0), child(0, 1), child(1, 1)]) {
                Some(img) => {
                    let _ = tiles::write_rgba(&path, &img);
                }
                None => {
                    let _ = fs::remove_file(&path);
                }
            }
        });
    }
    // Levels that are no longer needed (world got smaller)
    for level in levels + 1..=old.levels.max(levels) {
        let _ = fs::remove_dir_all(dim_dir.join((-(level as i32)).to_string()));
    }

    let _ = tiles::write_bytes(&state_path, &serde_json::to_vec(&new_state).unwrap_or_default());
    merge::<render::HeadOut>(&dim_dir, "k", "heads.json");
    merge::<render::DecorOut>(&dim_dir, "d", "decor.json");

    let bounds = (!present.is_empty()).then(|| {
        [
            present.iter().map(|r| r.0).min().unwrap(),
            present.iter().map(|r| r.1).min().unwrap(),
            present.iter().map(|r| r.0).max().unwrap(),
            present.iter().map(|r| r.1).max().unwrap(),
        ]
    });
    DimSummary {
        id: dim.id.clone(),
        slug: dim.slug.clone(),
        rendered: results.len() - failed.len(),
        removed: removed.len(),
        unchanged: current.len() - dirty.len(),
        chunks,
        errors,
        levels,
        bounds,
    }
}

/// One list per dimension for the 3D viewer from the per-region lists in `dir`: `heads.json`
/// (player heads, `k/`) and `decor.json` (banner patterns, pot sherds, `d/`).
fn merge<T: Serialize + serde::de::DeserializeOwned>(dim_dir: &Path, dir: &str, file: &str) {
    let mut all: Vec<T> = vec![];
    if let Ok(entries) = fs::read_dir(dim_dir.join(dir)) {
        let mut files: Vec<PathBuf> = entries.flatten().map(|e| e.path()).collect();
        files.sort();
        for f in files {
            if let Some(list) = fs::read(&f).ok().and_then(|b| serde_json::from_slice::<Vec<T>>(&b).ok()) {
                all.extend(list);
            }
        }
    }
    let _ = tiles::write_bytes(&dim_dir.join(file), &serde_json::to_vec(&all).unwrap_or_default());
}

#[derive(Serialize)]
struct MapsJson<'a> {
    generated: u64,
    tile_size: usize,
    spawn: Option<level::Spawn>,
    /// texture tables (blocks.json / atlas.png / b/ tiles) exist; the value changes with them
    #[serde(skip_serializing_if = "Option::is_none")]
    blocks: Option<&'a str>,
    /// stacks with every cave (`c/`) exist next to `v/`
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    caves: bool,
    dimensions: Vec<MapDim<'a>>,
}

#[derive(Serialize)]
struct MapDim<'a> {
    id: &'a str,
    slug: &'a str,
    /// region bounds [min_x, min_z, max_x, max_z]
    bounds: Option<[i32; 4]>,
    min_zoom: i32,
    /// only when smaller than the vanilla default
    #[serde(skip_serializing_if = "Option::is_none")]
    border: Option<level::Border>,
}

/// Viewers reload every tile when `generated` changes: keep the old time when nothing was rendered
/// and the rest of the file (`old`) is the same.
fn keep_generated(maps: &mut MapsJson, old: &[u8]) {
    let now = maps.generated;
    let Some(before) = serde_json::from_slice::<serde_json::Value>(old).ok().and_then(|v| v["generated"].as_u64()) else { return };
    maps.generated = before;
    if serde_json::to_vec(maps).unwrap_or_default() != old {
        maps.generated = now;
    }
}

fn main() {
    let args = match parse_args() {
        Ok(a) => a,
        Err(e) => {
            eprintln!("{e}");
            std::process::exit(2);
        }
    };
    let _ = rayon::ThreadPoolBuilder::new().num_threads(args.threads).build_global();
    let start = Instant::now();

    let dims = discover(&args.world, &args.extra);
    let progress = Progress::start(&args.out, &dims);
    let assets = match assets::Assets::load(args.client.as_deref(), &args.out) {
        Ok(a) => a,
        Err(e) => {
            eprintln!("block textures unavailable, using map colours: {e}");
            None
        }
    };
    let summaries: Vec<DimSummary> = dims
        .iter()
        .map(|d| {
            let vis = render::Visibility { reach: args.cave_reach, all_caves: args.all_caves };
            process(d, &args.out, args.force, assets.as_ref(), &vis, progress.as_ref())
        })
        .collect();

    let mut maps = MapsJson {
        generated: SystemTime::now().duration_since(UNIX_EPOCH).map_or(0, |d| d.as_secs()),
        tile_size: render::SIZE,
        spawn: level::spawn(&args.world),
        blocks: assets.as_ref().map(|a| a.stamp()),
        caves: args.all_caves && assets.is_some(),
        dimensions: dims
            .iter()
            .zip(&summaries)
            .filter(|(_, s)| s.bounds.is_some())
            .map(|(d, s)| MapDim {
                id: &s.id,
                slug: &s.slug,
                bounds: s.bounds,
                min_zoom: -(s.levels as i32),
                border: level::border(&args.world, d.region_dir.parent(), d.id == "minecraft:overworld"),
            })
            .collect(),
    };
    if summaries.iter().all(|s| s.rendered + s.removed == 0) {
        keep_generated(&mut maps, &fs::read(args.out.join("maps.json")).unwrap_or_default());
    }
    let _ = fs::create_dir_all(&args.out);
    let tmp = args.out.join("maps.json.tmp");
    if fs::write(&tmp, serde_json::to_vec(&maps).unwrap_or_default()).is_ok() {
        let _ = fs::rename(&tmp, args.out.join("maps.json"));
    }

    if let Some(p) = &progress {
        let _ = fs::remove_file(&p.path);
    }

    let ok = summaries.iter().all(|s| s.errors.is_empty());
    println!(
        "{}",
        serde_json::json!({ "ok": ok, "ms": start.elapsed().as_millis() as u64, "dimensions": summaries })
    );
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn zoom_levels() {
        let set = |v: &[(i32, i32)]| v.iter().copied().collect::<BTreeSet<_>>();
        assert_eq!(levels_for(&set(&[])), 0);
        assert_eq!(levels_for(&set(&[(0, 0)])), 1);
        assert_eq!(levels_for(&set(&[(-1, 0), (0, 0)])), 1);
        assert_eq!(levels_for(&set(&[(-2, 0), (1, 0)])), 2);
        assert_eq!(levels_for(&set(&[(-100, 0), (100, 0)])), MAX_LEVELS);
    }

    #[test]
    fn generated_is_kept_when_nothing_changed() {
        let maps = |generated, caves| MapsJson { generated, tile_size: 512, spawn: None, blocks: None, caves, dimensions: vec![] };
        let old = serde_json::to_vec(&maps(5, false)).unwrap();
        let after = |mut m: MapsJson, old: &[u8]| {
            keep_generated(&mut m, old);
            m.generated
        };
        assert_eq!(after(maps(9, false), &old), 5);
        assert_eq!(after(maps(9, true), &old), 9);
        assert_eq!(after(maps(9, false), b""), 9);
    }

    #[test]
    fn parent_tiles_of_negative_regions() {
        // floor division keeps -1 and 0 in different parents
        assert_eq!((-1i32).div_euclid(2), -1);
        assert_eq!(0i32.div_euclid(2), 0);
        assert_eq!((-2i32).div_euclid(2), -1);
    }

    #[test]
    fn slugs() {
        assert_eq!(dimension("minecraft:the_nether", PathBuf::new()).slug, "the_nether");
        assert_eq!(dimension("mymod:sky/islands", PathBuf::new()).slug, "mymod_sky_islands");
        assert_eq!(dimension("minecraft:the_nether", PathBuf::new()).ceiling, Some(127));
        assert_eq!(dimension("minecraft:overworld", PathBuf::new()).ceiling, None);
    }
}
