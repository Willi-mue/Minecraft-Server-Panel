"""Writes data/ of the pack places: one beautiful building per file in tools/places/, see PLACES.

Run from the repo root: python -I datapacks/tools/gen_places.py datapacks data/jars/vanilla-26.3.jar [blocks.json]
blocks.json (optional) is the block report of the server jar (--reports); with it every block state is checked.
Look at a building without the game: tools/preview_place.py.

Each file has a dict PLACE and build(variant, seed) -> Template. PLACE:
  biomes      where it stands ("#is_forest" = tag)
  ground      y of the ground block in the template; below it lies what is buried
  adaptation  "beard_thin" (only with ground 0) shapes the terrain to the building, "none" leaves it
  spacing, separation  in chunks, see random_spread; variants = number of templates (1, 2 …)
  rules       aging of single blocks: (block, chance, other block)
  loot        "chests/<id>_…" / "archaeology/<id>…": loot table
  soil, look  ground block and biome of the preview
"""
import gzip
import importlib
import io
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import gen_structures as gs  # noqa: E402

gs.NS = NS = "places"  # its helpers now point into this pack
# Name -> number for seed and salt. Never renumber: that moves the buildings in existing worlds (1 was the tree house).
PLACES = {"statue": 0, "witch_garden": 2, "hunting_lodge": 3, "mushroom_house": 4, "stone_circle": 5, "oasis": 6, "hot_spring": 7}
SALT = 826004100


def load(name):
    return importlib.import_module(f"places.{name}")


def template(name, variant):
    return load(name).build(variant, 1000 * variant + PLACES[name])


def files_of(name):
    place = load(name).PLACE
    own, n = f"{NS}/worldgen/", place["variants"]
    assert place["adaptation"] == "none" or place["ground"] == 0, name
    files = {f"{NS}/structure/{name}_{v}.nbt": template(name, v) for v in range(1, n + 1)}
    files[f"{NS}/tags/worldgen/biome/has_structure/{name}.json"] = gs.biome_tag(place["biomes"])
    files[f"{own}processor_list/{name}.json"] = gs.processors(*place["rules"]) if place["rules"] else {"processors": []}
    files[f"{own}template_pool/{name}.json"] = gs.pool([gs.element(f"{NS}:{name}_{v}", f"{NS}:{name}") for v in range(1, n + 1)])
    files[f"{own}structure/{name}.json"] = gs.structure(name, name, -place["ground"], place["adaptation"],
                                                                liquid_settings="ignore_waterlogging")
    files[f"{own}structure_set/{name}.json"] = gs.structure_set(
        [(name, 1)], place["spacing"], place["separation"], SALT + PLACES[name])
    for table, content in place["loot"].items():
        assert table.split("/")[1].startswith(name), table
        files[f"{NS}/loot_table/{table}.json"] = content
    return files


def check_states(t, report):
    """The game silently takes the default for a property or value it does not know."""
    t.finish()
    for pos, (name, props, _) in t.b.items():
        known = report.get(f"minecraft:{name}")
        assert known, (pos, "no such block", name)
        for k, v in props.items():
            assert v in known.get("properties", {}).get(k, ()), (pos, name, k, v, known.get("properties"))


def main():
    root, jar = Path(sys.argv[1]), sys.argv[2]
    with zipfile.ZipFile(jar) as outer:
        inner = next(n for n in outer.namelist() if re.fullmatch(r"META-INF/versions/.*\.jar", n))
        game = zipfile.ZipFile(io.BytesIO(outer.read(inner)))
    version = json.loads(game.read("version.json"))["world_version"]
    files = {}
    for name in PLACES:
        files |= files_of(name)
    files[f"{NS}/tags/worldgen/structure/places.json"] = {"values": [f"{NS}:{name}" for name in PLACES]}
    gs.check(files, game)
    if len(sys.argv) > 3:
        report = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
        for f in files.values():
            if isinstance(f, gs.Template):
                check_states(f, report)
    data = root / "places" / "data"
    shutil.rmtree(data, ignore_errors=True)
    for path, f in files.items():
        out = data / path
        out.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(f, gs.Template):
            out.write_bytes(gzip.compress(b"\x0a\0\0" + f.nbt(version), mtime=0))
        else:
            out.write_text(json.dumps(f, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("places", len(files), "files, data version", version)


if __name__ == "__main__":
    main()
