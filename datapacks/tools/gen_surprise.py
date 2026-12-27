"""Writes the loot table of the surprise data pack: every survival item, equally likely.

Needs the server's registry report (java -DbundlerMainClass=net.minecraft.data.Main -jar server.jar --reports):
python -I datapacks/tools/gen_surprise.py generated/reports/registries.json datapacks/surprise
"""
import json
import re
import sys
from pathlib import Path

# Creative / operator items, and spawn eggs (a dragon or wither from an egg would decide a run)
NOT = re.compile(r":(air|barrier|bedrock|light|jigsaw|debug_stick|knowledge_book|spawner|trial_spawner|vault|"
                 r"end_portal_frame|petrified_oak_slab|reinforced_deepslate|farmland|dirt_path|.*command_block.*|"
                 r"structure_.*|test_.*|.*_spawn_egg)$")

items = sorted(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["minecraft:item"]["entries"])
items = [i for i in items if not NOT.search(i)]
out = Path(sys.argv[2]) / "data/surprise/loot_table/item.json"
out.parent.mkdir(parents=True, exist_ok=True)
rows = ",\n".join(f'  {{ "type": "minecraft:item", "name": "{i}" }}' for i in items)
out.write_text(f'{{ "pools": [ {{ "rolls": 1, "entries": [\n{rows}\n] }} ] }}\n', encoding="utf-8", newline="\n")
print(len(items), "items")
