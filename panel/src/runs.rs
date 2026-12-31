//! Times of the dragon runs (data pack `run`). A data pack cannot write files, so the pack keeps its finished runs
//! in the command storage `run:data` and the panel copies them, whenever Minecraft has saved it, into
//! `<Instance.root>/runs.json` (all runs, also of older worlds) and `runs.csv` (the same as a table for Excel, with
//! the difference to the fastest run).

use std::sync::Mutex;

use serde_json::{Map, Value, json};

use crate::error::Result;
use crate::instances::Instance;
use crate::invalid;
use crate::nbt::{self, Compound, Tag};
use crate::players;
use crate::util::{local_now, lock, read_json, to_json_indent, write_atomic};

const GOALS: [(&str, &str); 7] = [
    ("iron", "Eisen"),
    ("nether", "Nether"),
    ("fortress", "Netherfestung"),
    ("blaze", "Lohenrute"),
    ("stronghold", "Endportal-Festung"),
    ("end", "Das Ende"),
    ("dragon", "Enderdrache"),
];

static LOCK: Mutex<()> = Mutex::new(());

/// Runs in the world's command storage, as saved last (26.x layout).
fn stored(inst: &Instance) -> Vec<Compound> {
    let file = players::world(inst).join("data/run/command_storage.dat");
    let Ok((_, root)) = nbt::load(&file) else {
        return vec![];
    };
    let runs = root
        .compound("data")
        .and_then(|c| c.compound("contents"))
        .and_then(|c| c.compound("data"))
        .and_then(|c| c.get("runs"));
    let Some(Tag::List(_, runs)) = runs else {
        return vec![];
    };
    runs.iter()
        .filter_map(|r| match r {
            Tag::Compound(c) => Some(c.clone()),
            _ => None,
        })
        .collect()
}

/// Add the world's new runs to `runs.json` and bring `runs.csv` up to date.
pub fn collect(inst: &Instance) -> Result<()> {
    let found = stored(inst);
    if found.is_empty() {
        return Ok(());
    }
    let _g = lock(&LOCK);
    let file = inst.root().join("runs.json");
    let mut runs: Vec<Value> = match read_json(&file) {
        Some(Value::Array(a)) => a,
        // Never replace a file that is there but unreadable: it may hold the runs of older worlds
        _ if file.exists() => return invalid!("{} is damaged", file.display()),
        _ => vec![],
    };
    let known = runs.len();
    for r in found {
        let int = |c: &Compound, key: &str| c.get(key).and_then(Tag::as_i64);
        let (Some(id), Some(ticks)) = (int(&r, "id"), int(&r, "ticks")) else {
            continue;
        };
        if runs.iter().any(|k| k["id"] == json!(id)) {
            continue;
        }
        let goals: Map<String, Value> = GOALS
            .iter()
            .filter_map(|(g, _)| Some((g.to_string(), json!(int(r.compound("t")?, g)?))))
            .collect();
        runs.push(json!({
            "id": id, "date": local_now("%Y-%m-%d %H:%M"), "won": int(&r, "won") == Some(1),
            "ticks": ticks, "deaths": int(&r, "deaths").unwrap_or(0), "goals": goals,
        }));
    }
    if runs.len() > known {
        write_atomic(&file, to_json_indent(&json!(runs), 1).as_bytes())?;
    }
    // Compared every time: a table that was open in Excel could not be replaced then
    let csv = table(&runs);
    let file = inst.root().join("runs.csv");
    if std::fs::read(&file).ok().as_deref() != Some(csv.as_bytes()) {
        write_atomic(&file, csv.as_bytes())?;
    }
    Ok(())
}

fn time(ticks: i64) -> String {
    let s = ticks / 20;
    format!("{}:{:02}:{:02}", s / 3600, s / 60 % 60, s % 60)
}

fn delta(ticks: i64, best: Option<i64>) -> String {
    match best {
        Some(b) if ticks < b => format!("-{}", time(b - ticks)),
        Some(b) => format!("+{}", time(ticks - b)),
        None => String::new(),
    }
}

/// Semicolons and a BOM: that is how a German Excel opens it with a double click.
fn table(runs: &[Value]) -> String {
    let best = runs
        .iter()
        .filter(|r| r["won"] == json!(true))
        .min_by_key(|r| r["ticks"].as_i64());
    let mut out = String::from("\u{feff}Datum;Ergebnis;Tode;Zeit;Delta");
    for (_, name) in GOALS {
        out += &format!(";{name};Delta {name}");
    }
    for r in runs {
        let won = r["won"] == json!(true);
        let ticks = r["ticks"].as_i64().unwrap_or(0);
        let total = best.filter(|_| won).and_then(|b| b["ticks"].as_i64());
        out += &format!(
            "\r\n{};{};{};{};{}",
            r["date"].as_str().unwrap_or(""),
            if won { "geschafft" } else { "gescheitert" },
            r["deaths"],
            time(ticks),
            delta(ticks, total),
        );
        for (g, _) in GOALS {
            match r["goals"][g].as_i64() {
                Some(t) => {
                    let b = best.and_then(|b| b["goals"][g].as_i64());
                    out += &format!(";{};{}", time(t), delta(t, b));
                }
                None => out += ";;",
            }
        }
    }
    out + "\r\n"
}

#[cfg(test)]
mod tests {
    use super::*;

    fn save(inst: &Instance, runs: &[(i32, i8, i32, i32)]) {
        let list: Vec<Tag> = runs
            .iter()
            .map(|&(id, won, nether, ticks)| {
                let mut c = Compound::default();
                c.insert("id", Tag::Int(id));
                c.insert("won", Tag::Byte(won));
                c.insert("ticks", Tag::Int(ticks));
                c.compound_mut("t").insert("nether", Tag::Int(nether));
                Tag::Compound(c)
            })
            .collect();
        let mut root = Compound::default();
        root.compound_mut("data")
            .compound_mut("contents")
            .compound_mut("data")
            .insert("runs", Tag::List(nbt::COMPOUND, list));
        let file = players::world(inst).join("data/run/command_storage.dat");
        std::fs::create_dir_all(file.parent().unwrap()).unwrap();
        nbt::save(&file, "", &root).unwrap();
    }

    #[test]
    fn keeps_runs_of_older_worlds_and_shows_deltas() {
        let _t = crate::testutil::data_dir();
        let inst = Instance::main();
        collect(&inst).unwrap();
        assert!(!inst.root().join("runs.csv").exists());
        save(&inst, &[(1, 1, 12000, 72000), (2, 0, 10000, 20000)]);
        collect(&inst).unwrap();
        collect(&inst).unwrap();
        // A new world: other runs in the storage
        save(&inst, &[(3, 1, 13200, 70800)]);
        collect(&inst).unwrap();
        let csv = std::fs::read_to_string(inst.root().join("runs.csv")).unwrap();
        let rows: Vec<Vec<&str>> = csv.lines().map(|l| l.split(';').collect()).collect();
        assert_eq!(rows.len(), 4);
        assert!(rows.iter().all(|r| r.len() == rows[0].len()));
        assert_eq!(rows[1][1..5], ["geschafft", "0", "1:00:00", "+0:01:00"]);
        assert_eq!(rows[1][7..9], ["0:10:00", "-0:01:00"]);
        assert_eq!(rows[2][1..5], ["gescheitert", "0", "0:16:40", ""]);
        assert_eq!(rows[3][3..5], ["0:59:00", "+0:00:00"]);
        // A damaged list is left alone
        std::fs::write(inst.root().join("runs.json"), "[{").unwrap();
        assert!(collect(&inst).is_err());
        assert_eq!(std::fs::read(inst.root().join("runs.json")).unwrap(), b"[{");
    }
}
