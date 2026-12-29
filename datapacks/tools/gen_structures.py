"""Writes data/ of the packs structures (ruins), dungeons and villages: buildings (NBT templates) and world generation files.

Run from the repo root: python -I datapacks/tools/gen_structures.py datapacks data/jars/vanilla-26.3.jar
The server jar gives the village house pools (vanilla entries are kept, ours are appended) and the data
version, so run it again with the new jar after a Minecraft update.

Template axes: x east, y up, z south. Cells that are not set leave the terrain as it is.
"""
import gzip
import io
import json
import math
import random
import re
import shutil
import struct
import sys
import zipfile
from pathlib import Path

NS = "structures"
RUIN_SPACING = 45     # chunks; measured with /locate: about as many ruins as villages (they fit more biomes)
DUNGEON_SPACING = 70  # 3 to 4 times rarer than villages
NIGHTMARE_SPACING = 110  # the three hardcore fortresses together
ARMED = {"zombie", "husk", "drowned", "skeleton", "stray", "bogged", "parched", "wither_skeleton"}  # can use weapons and armour
DIRS = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
OPP = {"north": "south", "south": "north", "west": "east", "east": "west"}
LEFT = {"north": "west", "west": "south", "south": "east", "east": "north"}  # counterclockwise


# ---------------------------------------------------------------- NBT

class Byte(int):
    pass


class Short(int):
    pass


class Double(float):
    pass


def tag(v):
    """(type id, payload) of a Python value: int = Int, float = Float, str, list, dict."""
    if isinstance(v, Byte):
        return 1, struct.pack(">b", v)
    if isinstance(v, Short):
        return 2, struct.pack(">h", v)
    if isinstance(v, int):
        return 3, struct.pack(">i", v)
    if isinstance(v, Double):
        return 6, struct.pack(">d", v)
    if isinstance(v, float):
        return 5, struct.pack(">f", v)
    if isinstance(v, str):
        b = v.encode()
        return 8, struct.pack(">H", len(b)) + b
    if isinstance(v, list):
        items = [tag(x) for x in v]
        kind = items[0][0] if items else 0
        assert all(t == kind for t, _ in items)
        return 9, struct.pack(">bi", kind, len(items)) + b"".join(p for _, p in items)
    out = b""
    for k, x in v.items():
        t, p = tag(x)
        out += struct.pack(">b", t) + tag(k)[1] + p
    return 10, out + b"\0"


# ---------------------------------------------------------------- templates

def parse(state):
    m = re.fullmatch(r"([a-z_0-9]+)(?:\[(.*)\])?", state)
    assert m, state
    return m[1], dict(p.split("=") for p in m[2].split(",")) if m[2] else {}


# Everything that is not a full cube: nothing connects to it or hangs from it.
THIN = re.compile(
    r".*(_stairs|_slab|_fence|_wall|_pane|_bars|_door|_trapdoor|_carpet|_bed|_banner|torch|lantern|_chain|_plate|_skull"
    r"|candle|_leaves)|potted_.*|air|ladder|vine|cobweb|campfire|soul_campfire|chest|water|short_grass|fern|dead_bush"
    r"|lily_pad|pale_hanging_moss|mangrove_roots|powder_snow|trial_spawner|vault|poppy|dandelion|cornflower|azure_bluet|oxeye_daisy|snow|jigsaw|dirt_path|composter|cauldron|water_cauldron"
    r"|rail|end_rod|lava|wheat|carrots|potatoes|beetroots|pointed_dripstone|decorated_pot|soul_fire|lectern|spawner|enchanting_table|brewing_stand|bell|lightning_rod|smoker_|brown_mushroom|azalea|flowering_azalea|cake|farmland|carved_pumpkin|melon|pumpkin"
    r"|jack_o_lantern|bubble_column|red_mushroom|sweet_berry_bush|hanging_roots|spore_blossom|flower_pot|moss_carpet|suspicious_gravel|cactus|bamboo|sugar_cane|.*_head|.*_button|.*_sign|small_amethyst_bud|glow_lichen|fire|cocoa|leaf_litter|wildflowers|pink_petals|lily_of_the_valley|blue_orchid|allium|.*_tulip|firefly_bush|bush")
WOOD_STATE = "powered=false,waterlogged=false"


class Template:
    def __init__(self, w, h, d, seed=1):
        self.size = (w, h, d)
        self.b = {}
        self.entities = []
        self.rng = random.Random(seed)

    def set(self, x, y, z, state, nbt=None):
        w, h, d = self.size
        assert 0 <= x < w and 0 <= y < h and 0 <= z < d, (x, y, z, self.size, state)
        name, props = parse(state)
        self.b[x, y, z] = (name, props, nbt)

    def get(self, x, y, z):
        return self.b.get((x, y, z), (None, {}, None))[0]

    def free(self, x, y, z):
        return self.get(x, y, z) in (None, "air")

    def full(self, x, y, z):
        name = self.get(x, y, z)
        return name is not None and not THIN.fullmatch(name)

    def box(self, x0, y0, z0, x1, y1, z1, mat):
        """mat: a state or a function returning one."""
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    self.set(x, y, z, mat() if callable(mat) else mat)

    def shell(self, x0, y0, z0, x1, y1, z1, wall, floor):
        self.box(x0, y0, z0, x1, y1, z1, wall)
        self.box(x0 + 1, y0 + 1, z0 + 1, x1 - 1, y1 - 1, z1 - 1, "air")
        self.box(x0 + 1, y0, z0 + 1, x1 - 1, y0, z1 - 1, floor)

    def mix(self, *weighted):
        """Material that varies per block: mix("a", 3, "b", 1)."""
        return lambda: self.rng.choices(weighted[::2], weighted[1::2])[0]

    def entity(self, x, y, z, kind, **nbt):
        """Stands in the middle of the cell."""
        self.entities.append({"nbt": {"id": f"minecraft:{kind}", **nbt}, "blockPos": [x, y, z],
                              "pos": [Double(x + 0.5), Double(y), Double(z + 0.5)]})

    def trial_spawner(self, x, y, z, config, ominous=True):
        """Ominous from the start: more pressure on players who hide. The config also names the key it drops."""
        self.set(x, y, z, f"trial_spawner[ominous={str(ominous).lower()},trial_spawner_state=inactive]", {
            "id": "minecraft:trial_spawner", "normal_config": f"{NS}:{config}", "ominous_config": f"{NS}:{config}"})

    def vault(self, x, y, z, key, table):
        """Pays every player once, for the right key only."""
        self.set(x, y, z, "vault[facing=south,ominous=true,vault_state=inactive]", {
            "id": "minecraft:vault", "config": {"key_item": key_item(key), "loot_table": f"{NS}:chests/{table}"}})

    def chance(self, p):
        return self.rng.random() < p

    def chest(self, x, y, z, facing, table):
        self.set(x, y, z, f"chest[facing={facing},type=single,waterlogged=false]",
                 {"id": "minecraft:chest", "LootTable": table if ":" in table else f"{NS}:chests/{table}"})

    def barrel(self, x, y, z, facing="up", table=None, open_=False):
        nbt = {"id": "minecraft:barrel"}
        if table:
            nbt["LootTable"] = table if ":" in table else f"{NS}:chests/{table}"
        self.set(x, y, z, f"barrel[facing={facing},open={str(open_).lower()}]", nbt)

    def pot(self, x, y, z, facing="south"):
        self.set(x, y, z, f"decorated_pot[cracked=false,facing={facing},waterlogged=false]", {"id": "minecraft:decorated_pot"})

    def skull(self, x, y, z, state):
        self.set(x, y, z, state, {"id": "minecraft:skull"})

    def lantern(self, x, y, z, hanging=False, soul=False):
        self.set(x, y, z, f"{'soul_' if soul else ''}lantern[hanging={str(hanging).lower()},waterlogged=false]")

    def trapdoor(self, x, y, z, wood, facing):
        self.set(x, y, z, f"{wood}_trapdoor[facing={facing},half=bottom,open=true,{WOOD_STATE}]")

    def jigsaw(self, x, y, z, facing, name, target, pool, final="minecraft:air"):
        upright = facing in ("up", "down")
        top = {"up": "north", "down": "south"}.get(facing, "up")
        self.set(x, y, z, f"jigsaw[orientation={facing}_{top}]", {
            "id": "minecraft:jigsaw", "name": name, "target": target, "pool": pool,
            "final_state": final, "joint": "rollable" if upright else "aligned"})

    def spawner(self, x, y, z, mob, gear=None, hard=False):
        dim = {"min_inclusive": 0, "max_inclusive": 8}  # the rooms have a few lights
        data = {"entity": {"id": f"minecraft:{mob}"}, "custom_spawn_rules": {"block_light_limit": dim, "sky_light_limit": dim}}
        if gear and mob in ARMED:  # drops nothing: diamond gear must not come from a spawner
            data["equipment"] = {"loot_table": f"{NS}:equipment/{gear}", "slot_drop_chances": 0.0}
        self.set(x, y, z, "spawner", {
            "id": "minecraft:mob_spawner", "SpawnData": data, "SpawnPotentials": [{"weight": 1, "data": data}],
            "Delay": Short(20), "MinSpawnDelay": Short(200), "MaxSpawnDelay": Short(500 if hard else 800),
            "SpawnCount": Short(4 if hard else 3), "MaxNearbyEntities": Short(7 if hard else 5),
            "RequiredPlayerRange": Short(14 if hard else 10), "SpawnRange": Short(4)})

    # Jigsaw pieces are placed without neighbour updates, so connected shapes are worked out here.
    def finish(self):
        for (x, y, z), (name, props, _) in self.b.items():
            side = {k: self.b.get((x + dx, y, z + dz), (None, {}, None))[0] or "" for k, (dx, dz) in DIRS.items()}
            solid = {k: bool(n) and not THIN.fullmatch(n) for k, n in side.items()}
            if name.endswith("_fence"):
                for k, n in side.items():
                    props[k] = str(n.endswith("_fence") or solid[k]).lower()
            elif name.endswith("_pane") or name == "iron_bars":
                for k, n in side.items():
                    props[k] = str(n.endswith(("_pane", "_bars", "_wall")) or solid[k]).lower()
            elif name.endswith("_wall"):
                above = self.get(x, y + 1, z)
                tall = self.full(x, y + 1, z) or (above or "").endswith("_wall")
                for k, n in side.items():
                    props[k] = ("tall" if tall else "low") if n.endswith(("_wall", "_pane", "_bars")) or solid[k] else "none"
                on = [k for k in DIRS if props[k] != "none"]
                props["up"] = str(on not in (["north", "south"], ["west", "east"]) or above not in (None, "air")).lower()
            elif name.endswith("_stairs"):
                props.setdefault("half", "bottom")
                props["shape"] = self.stair_shape(x, y, z, props)
            elif name.endswith("_slab"):
                props.setdefault("type", "bottom")
            elif name.endswith("_leaves"):
                props.update(persistent="true", distance="7")
            else:
                continue
            props["waterlogged"] = "false"

    def stair_shape(self, x, y, z, props):
        f = props["facing"]

        def stair(d):
            n, p, _ = self.b.get((x + DIRS[d][0], y, z + DIRS[d][1]), ("", {}, None))
            return p["facing"] if n.endswith("_stairs") and p.get("half", "bottom") == props["half"] else None

        front, back = stair(f), stair(OPP[f])
        if front in (LEFT[f], OPP[LEFT[f]]) and stair(OPP[front]) != f:
            return "outer_left" if front == LEFT[f] else "outer_right"
        if back in (LEFT[f], OPP[LEFT[f]]) and stair(back) != f:
            return "inner_left" if back == LEFT[f] else "inner_right"
        return "straight"

    def nbt(self, data_version):
        self.finish()
        palette, index, blocks = [], {}, []
        for (x, y, z), (name, props, nbt) in sorted(self.b.items(), key=lambda e: (e[0][1], e[0][2], e[0][0])):
            key = (name, tuple(sorted(props.items())))
            if key not in index:
                index[key] = len(palette)
                palette.append({"id": f"minecraft:{name}", **({"properties": props} if props else {})})
            blocks.append({"pos": [x, y, z], "state": index[key], **({"nbt": nbt} if nbt else {})})
        return tag({"DataVersion": data_version, "size": list(self.size), "palette": palette, "blocks": blocks,
                    "entities": self.entities})[1]


# ---------------------------------------------------------------- materials

class Pal:
    """Materials of a region. stone and brick also have _stairs / _slab."""

    def __init__(self, stone, brick, bricks, wood, roof, plaster, ground, moss=0.0):
        self.stone, self.brick, self.bricks, self.wood, self.roof = stone, brick, bricks, wood, roof
        self.plaster, self.ground, self.moss = plaster, ground, moss
        self.log = f"{wood}_log"
        self.wall = "sandstone_wall" if stone == "sandstone" else f"{brick}_wall"
        self.accent = "chiseled_sandstone" if stone == "sandstone" else "andesite"
        self.band = {"sandstone": "orange_terracotta", "mossy_cobblestone": "chiseled_stone_bricks"}.get(stone, "polished_andesite")


PALS = {
    "oak": Pal("cobblestone", "stone_brick", "stone_bricks", "oak", "spruce", "white_terracotta", "coarse_dirt", 0.25),
    "spruce": Pal("cobblestone", "stone_brick", "stone_bricks", "spruce", "dark_oak", "stripped_spruce_wood[axis=y]",
                  "podzol[snowy=false]", 0.2),
    "acacia": Pal("cobblestone", "mud_brick", "mud_bricks", "acacia", "acacia", "orange_terracotta", "coarse_dirt"),
    "sand": Pal("sandstone", "smooth_sandstone", "cut_sandstone", "jungle", "jungle", "smooth_sandstone", "sand"),
    "moss": Pal("mossy_cobblestone", "mossy_stone_brick", "mossy_stone_bricks", "dark_oak", "mangrove", "mud_bricks",
                "moss_block", 0.6),
    "snow": Pal("cobbled_deepslate", "stone_brick", "stone_bricks", "spruce", "spruce", "calcite", "snow_block"),
}
PLANTS = {"oak": ["short_grass", "poppy", "oxeye_daisy", "short_grass"], "spruce": ["fern", "short_grass"],
          "acacia": ["short_grass", "dead_bush"], "sand": ["dead_bush"], "moss": ["fern", "short_grass", "brown_mushroom"]}


def greenery(t, region, y, density):
    w, _, d = t.size
    for x in range(w):
        for z in range(d):
            if t.free(x, y, z) and t.get(x, y - 1, z) in ("grass_block", "coarse_dirt", "podzol", "moss_block", "sand") \
                    and t.chance(density):
                t.set(x, y, z, t.rng.choice(PLANTS[region]))


def vines(t, p, amount):
    """Vines on outer faces of walls; none in dry regions."""
    w, _, d = t.size
    for x, y, z in list(t.b):
        if not t.full(x, y, z) or not t.chance(amount * p.moss):
            continue
        for k, (dx, dz) in DIRS.items():
            c = (x + dx, y, z + dz)
            if 0 <= c[0] < w and 0 <= c[2] < d and c not in t.b and t.chance(0.5):
                on = {s: str(s == OPP[k]).lower() for s in (*DIRS, "up")}
                t.set(*c, "vine[" + ",".join(f"{s}={v}" for s, v in on.items()) + "]")


def rubble(t, p, y, cells, density):
    for x, z in cells:
        if t.free(x, y, z) and t.full(x, y - 1, z) and t.chance(density):
            t.set(x, y, z, t.rng.choice([p.stone, f"{p.stone}_slab", f"{p.stone}_wall", f"{p.brick}_slab",
                                         f"{p.brick}_stairs[facing={t.rng.choice(list(DIRS))}]"]))


# ---------------------------------------------------------------- small ruins

def watchtower(region, seed):
    p = PALS[region]
    t = Template(15, 19, 15, seed)
    c = 7
    stone = t.mix(p.stone, 5, p.bricks, 2, p.accent, 1)
    brick = t.mix(p.bricks, 5, p.stone, 1)
    ring = {(x, z): math.hypot(x - c, z - c) >= 3.6 for x in range(15) for z in range(15) if math.hypot(x - c, z - c) < 4.6}
    walls = [q for q, wall in ring.items() if wall]
    for (x, z), wall in ring.items():
        t.set(x, 0, z, stone())
        if not wall:
            t.box(x, 1, z, x, 17, z, "air")
            continue
        # Broken off slantwise: high in the north-west, low in the south-east
        h = min(15, max(3, round(12 - 0.7 * (x + z - 2 * c) + t.rng.uniform(-0.8, 0.8))))
        for y in range(1, h + 1):
            t.set(x, y, z, p.band if y in (5, 10) else stone() if y < 6 else brick())
        if h < 14 and t.chance(0.5):
            t.set(x, h + 1, z, f"{p.brick}_slab" if t.chance(0.5) else p.wall)
    for x, z in walls:
        for k, (dx, dz) in DIRS.items():
            X, Z = x + dx, z + dz
            if (X, Z) in ring:
                continue
            if t.free(X, 1, Z):  # battered foot, some stairs missing
                t.set(X, 0, Z, stone())
                if t.chance(0.8):
                    t.set(X, 1, Z, f"{p.stone}_stairs[facing={OPP[k]}]")
            if t.full(x, 13, z):  # rest of the fighting platform on corbels
                t.set(X, 11, Z, f"{p.brick}_stairs[facing={OPP[k]},half=top]")
                t.set(X, 12, Z, p.bricks)
                t.set(X, 13, Z, p.bricks if (X + Z) % 2 else f"{p.brick}_slab")
    for x, z in walls:
        for y in (13, 14, 15, 16):
            if (x, y, z) in t.b:
                t.set(x, y, z, "air")
    # Floors of planks on a beam; the side the wall fell on is gone
    for fy, reach in ((5, 1.8), (9, 0.2), (12, -2.2)):
        for (x, z), wall in ring.items():
            s = x + z - 2 * c + t.rng.uniform(-0.7, 0.7)
            if wall or s >= reach + 2 * (x == c - 2):
                continue
            t.set(x, fy, z, f"{p.log}[axis=z]" if x == c - 2 else f"{p.wood}_planks" if t.chance(0.8) else f"{p.wood}_slab[type=top]")
    for y in range(1, 13):
        t.set(c - 4, y, c, p.bricks)
        t.set(c - 3, y, c, "ladder[facing=east,waterlogged=false]")
    # Gate in the south, arrow slits
    z = c + 4
    t.box(c - 1, 1, z - 1, c + 1, 3, z + 1, "air")
    t.set(c - 1, 3, z, f"{p.brick}_stairs[facing=west,half=top]")
    t.set(c + 1, 3, z, f"{p.brick}_stairs[facing=east,half=top]")
    t.box(c - 1, 4, z, c + 1, 4, z, p.bricks)
    for x in (c - 2, c + 2):  # faded banners beside the gate
        if t.free(x, 4, z + 1):
            t.set(x, 4, z + 1, "brown_wall_banner[facing=south]", {"id": "minecraft:banner"})
    for y in (3, 7, 9):
        for x, z in ((c, c - 4), (c + 4, c)):
            if (x, y, z) in t.b:
                t.set(x, y, z, "air")
    t.chest(c - 1, 6, c - 2, "south", "ruin")
    t.barrel(c - 2, 6, c - 2, table="farm")
    t.set(c, 6, c - 3, "cobweb")
    t.set(c - 2, 10, c - 2, "cobweb")
    t.set(c + 2, 1, c - 1, "hay_block[axis=x]")
    t.set(c - 2, 13, c - 2, "campfire[facing=north,lit=false,signal_fire=false,waterlogged=false]")
    # Rubble where the top fell
    around = [(x, z) for x in range(15) for z in range(15) if (x, z) not in ring and x + z > 17]
    for x, z in around:
        if t.free(x, 1, z) and t.chance(0.35):
            t.set(x, 0, z, t.mix(p.ground, 3, p.stone, 2, "gravel", 2)())
    for x, z in ((12, 11), (11, 12)):
        t.set(x, 0, z, p.stone)
        t.set(x, 1, z, p.bricks)
    t.set(12, 2, 11, f"{p.brick}_stairs[facing=north]")
    rubble(t, p, 1, around, 0.45)
    rubble(t, p, 1, [(x, z) for (x, z), wall in ring.items() if not wall and x + z > 15], 0.4)
    vines(t, p, 0.18)
    return t


def farmhouse(region, seed):
    """Burnt-down farm: chimney and broken walls still stand, a scarecrow guards the overgrown field.
    (No abandoned camp: Minecraft has its own since 26.x.)"""
    p = PALS[region]
    t = Template(19, 12, 15, seed)
    x0, x1, z0, z1 = 1, 10, 2, 10
    stone = t.mix(p.stone, 5, p.bricks, 1, p.accent, 1)
    ash = t.mix(p.ground, 4, "gravel", 2, f"{p.wood}_planks", 2, "coal_block", 0.3)
    t.box(x0, 0, z0, x1, 0, z1, ash)
    t.box(x0, 1, z0, x1, 8, z1, "air")
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                h = round(2.6 + 1.7 * math.cos((x - x0) * 0.75) * math.cos((z - z0) * 0.6) + t.rng.uniform(-0.6, 0.6))
                t.set(x, 0, z, p.stone)
                for y in range(1, max(1, h) + 1):
                    t.set(x, y, z, stone() if y < 3 else p.plaster)
                if t.chance(0.35):
                    t.set(x, max(1, h) + 1, z, f"{p.stone}_slab" if h < 3 else f"{p.wood}_slab")
    # Charred frame: posts of different height, two rafters left
    for x, z, h in ((x0, z0, 5), (x1, z0, 4), (x0, z1, 5), (x1, z1, 2), (5, z0, 5), (5, z1, 4)):
        t.box(x, 1, z, x, h, z, f"{p.log}[axis=y]")
    t.box(x0, 5, z0 + 1, x0, 5, z1 - 1, f"stripped_{p.wood}_log[axis=z]")
    t.set(x0, 5, 6, "air")
    t.box(5, 6, z0, 5, 6, z0, f"{p.log}[axis=z]")
    for i, z in enumerate((3, 4, 5)):
        t.set(5, 6 + i, z, f"{p.roof}_stairs[facing=south]")
        t.set(4, 6 + i, z, f"{p.roof}_stairs[facing=south]") if i < 2 else None
    for x, y, z in ((3, 1, 7), (4, 1, 7), (5, 1, 7), (6, 1, 7)):  # fallen ridge beam
        t.set(x, y, z, f"stripped_{p.wood}_log[axis=x]")
    t.set(4, 2, 7, f"{p.roof}_slab")
    t.set(7, 1, 7, f"{p.roof}_stairs[facing=west]")
    # Chimney with hearth on the east side
    t.box(x1 - 1, 0, 5, x1 + 1, 4, 7, stone)
    t.box(x1 - 1, 1, 6, x1, 2, 6, "air")
    t.set(x1, 1, 6, "campfire[facing=west,lit=false,signal_fire=false,waterlogged=false]")
    t.box(x1, 5, 5, x1 + 1, 6, 7, stone)
    t.set(x1 - 1, 5, 6, f"{p.stone}_stairs[facing=east]")
    t.box(x1, 7, 6, x1 + 1, 9, 6, stone)
    t.set(x1, 7, 5, f"{p.stone}_stairs[facing=south]")
    t.set(x1 + 1, 7, 7, f"{p.stone}_stairs[facing=north]")
    t.set(x1, 10, 6, p.wall)
    # Door gap in the south, what is left of the furniture
    t.box(3, 1, z1, 4, 3, z1, "air")
    t.set(2, 1, z1 + 1, f"{p.wood}_trapdoor[facing=north,half=bottom,open=false,{WOOD_STATE}]")
    t.chest(2, 1, 3, "south", "ruin")
    t.set(3, 1, 3, "cobweb")
    t.pot(8, 1, 3)
    t.set(7, 1, 3, "cauldron")
    t.barrel(8, 1, 9, "west", "farm")
    rubble(t, p, 1, [(x, z) for x in range(x0 + 1, x1) for z in range(z0 + 1, z1)], 0.14)
    # Overgrown field with fence remains and the scarecrow
    for x in range(12, 19):
        for z in range(1, 14):
            if min(x - 12, 18 - x, z - 1, 13 - z) > 0 or t.chance(0.6):
                t.set(x, 0, z, "rooted_dirt" if z % 3 == 1 and region != "sand" else p.ground)
    for i in range(12, 19):
        for x, z in ((i, 1), (i, 13)):
            if t.chance(0.6):
                t.set(x, 0, z, p.ground)
                t.set(x, 1, z, f"{p.wood}_fence")
    for z in range(2, 13):
        if t.chance(0.6):
            t.set(18, 0, z, p.ground)
            t.set(18, 1, z, f"{p.wood}_fence")
    t.set(15, 1, 7, f"{p.wood}_fence")
    t.set(15, 2, 7, "hay_block[axis=y]")
    t.set(14, 2, 7, f"{p.wood}_fence")
    t.set(16, 2, 7, f"{p.wood}_fence")
    t.set(15, 3, 7, "carved_pumpkin[facing=south]")
    for x, z in ((13, 4), (16, 10), (14, 11)):
        t.set(x, 1, z, "pumpkin" if region in ("oak", "spruce", "moss") else "melon")
    t.set(13, 1, 9, "hay_block[axis=x]")
    t.set(13, 1, 10, "composter[level=2]")
    greenery(t, region, 1, 0.35)
    vines(t, p, 0.12)
    return t


WELL_G = 9  # y of the ground block in the well template


def well(region, seed):
    p = PALS[region]
    g = WELL_G
    t = Template(9, g + 8, 9, seed)
    stone = t.mix(p.stone, 4, p.bricks, 2)
    # Shaft with water at the bottom and a small chamber beside it
    t.box(2, 0, 2, 6, g, 6, stone)
    t.box(6, 2, 2, 8, 6, 6, stone)
    t.box(3, 1, 3, 5, 2, 5, "water[level=0]")
    t.box(3, 3, 3, 5, g + 3, 5, "air")
    t.box(6, 3, 3, 7, 5, 5, "air")
    t.box(6, 3, 3, 6, 5, 3, p.wall)
    t.box(6, 5, 4, 6, 5, 5, f"{p.brick}_slab[type=top]")
    t.chest(7, 3, 4, "west", "ruin")
    t.pot(7, 3, 5, "west")
    t.set(7, 5, 3, "cobweb")
    for y in range(1, g + 1):
        if y != 6:  # a broken rung
            t.set(2, y, 4, p.bricks)
            t.set(3, y, 4, f"ladder[facing=east,waterlogged={str(y < 3).lower()}]")
    # Paving, worn at the edges
    for x in range(9):
        for z in range(9):
            edge = x in (0, 8) or z in (0, 8)
            if not (3 <= x <= 5 and 3 <= z <= 5) and (not edge or t.chance(0.55)):
                t.set(x, g, z, t.mix(p.stone, 3, p.bricks, 2, "gravel", 1, p.ground, 2 * edge)())
    # Rim, posts and half a roof
    for x in range(2, 7):
        for z in range(2, 7):
            if x in (2, 6) or z in (2, 6):
                t.set(x, g + 1, z, p.bricks if (x + z) % 3 else p.stone)
    t.set(6, g + 1, 5, f"{p.brick}_stairs[facing=west]")
    t.set(5, g + 1, 6, f"{p.brick}_slab")
    for x, z in ((2, 2), (6, 2), (2, 6)):
        t.box(x, g + 2, z, x, g + 4, z, f"{p.wood}_fence")
    t.set(6, g + 2, 6, f"{p.wood}_fence")
    for x in range(1, 8):
        for z, y, f in ((1, 4, "south"), (2, 5, "south"), (3, 6, "south"), (5, 6, "north"), (6, 5, "north"), (7, 4, "north")):
            if z < 4 or x <= 3 + t.rng.randint(0, 1):
                t.set(x, g + y, z, f"{p.roof}_stairs[facing={f}]")
        if x < 7:
            t.set(x, g + 7, 4, f"{p.roof}_slab")
            t.set(x, g + 6, 4, f"stripped_{p.wood}_log[axis=x]")
    for z in (3, 4, 5):
        t.set(2, g + 5, z, f"{p.wood}_planks")
        if z < 5:
            t.set(6, g + 5, z, f"{p.wood}_planks")
    t.box(4, g + 4, 4, 4, g + 5, 4, "iron_chain[axis=y,waterlogged=false]")
    t.set(4, g + 3, 4, "cauldron")
    for x, z in ((7, 6), (6, 7), (8, 7)):  # fallen part of the roof
        t.set(x, g, z, p.stone)
        t.set(x, g + 1, z, f"{p.roof}_stairs[facing=west]" if x == 7 else f"{p.roof}_slab")
    rubble(t, p, g + 1, [(x, 8) for x in range(9)] + [(8, z) for z in range(9)], 0.25)
    vines(t, p, 0.1)
    return t


# ---------------------------------------------------------------- dungeons

class Dungeon:
    """Materials, monsters and difficulty of a kind of dungeon. The treasure lies in a vault; the key comes from the
    trial spawner in the hall, so digging straight to the treasure is no use. tier: 1 easy to 4 hardcore, see TIERS."""
    tier = 1
    depth = 60  # y of the ground block in the entrance: whole turns of the stairs, see SURFACE
    mobs = {}
    soul = False
    third, rock, carpet = "andesite", "stone", "red"
    rim = ("stone_brick", "mossy_stone_bricks")  # around the middle of the hall: stairs, floor
    wall_block = None
    own_room = None
    # Fortresses only: wings, middle of the floors, back of the vaults, fire bowls
    wings, core, glow, back = None, "sculk", "crying_obsidian", "obsidian"
    fire = ("soul_soil", "soul_fire")

    def __init__(self, id, **look):
        self.id = id
        self.__dict__.update(look)
        self.pool = f"{NS}:dungeon/{id}/"
        self.hard = self.tier >= 3
        self.loot = ("easy", "normal", "hard", "hard")[self.tier - 1]
        self.fighter, self.archer = ((None, None), ("normal_fighter", "normal_archer"), *[("hard_fighter", "hard_archer")] * 2)[self.tier - 1]
        self.wall_block = self.wall_block or f"{self.brick}_wall"

    def mob(self, kind):
        return self.mobs.get(kind, kind)

    def walls(self, t):
        return t.mix(self.bricks, 6, self.rough, 1, self.third, 1)

    def light(self, t, x, y, z, hanging=False):
        t.lantern(x, y, z, hanging, self.soul)

    def door(self, t, facing, x, z, name, target, pool, floor=0):
        """Opening 3 wide, 3 high in the wall at (x, z); the jigsaw sits in its middle at the bottom."""
        dx, dz = (1, 0) if facing in ("north", "south") else (0, 1)
        low, high = ("west", "east") if dx else ("north", "south")
        t.box(x - dx, floor + 1, z - dz, x + dx, floor + 3, z + dz, "air")
        t.set(x - dx, floor + 3, z - dz, f"{self.brick}_stairs[facing={low},half=top]")
        t.set(x + dx, floor + 3, z + dz, f"{self.brick}_stairs[facing={high},half=top]")
        for i in (-2, 2):
            if (x + i * dx, floor + 2, z + i * dz) in t.b:
                t.set(x + i * dx, floor + 2, z + i * dz, self.accent)
        t.jigsaw(x, floor + 1, z, facing, name, target, pool)

    def entry(self, t, x, z, floor=0):
        self.door(t, "south", x, z, f"{NS}:in", f"{NS}:out", "minecraft:empty", floor)

    def exit(self, t, facing, x, z, pool, floor=0):
        self.door(t, facing, x, z, f"{NS}:out", f"{NS}:in", self.pool + pool, floor)

    def webs(self, t, amount):
        """Cobwebs where wall and ceiling meet."""
        for (x, y, z), (name, _, _) in list(t.b.items()):
            if name == "air" and t.full(x, y + 1, z) and t.chance(amount) \
                    and any(t.full(x + dx, y, z + dz) for dx, dz in DIRS.values()):
                t.set(x, y, z, "cobweb")


TURN = 12  # blocks down per turn of the stairs
# y of the ground block in the entrance templates: whole turns. The rooms lie at one height below the entrance, up
# to 80 blocks away: with two turns (15 blocks of earth over the hall) they stuck out of slopes, rivers and coasts.
SURFACE = Dungeon.depth
BASE = 8  # depth of the ground around the entrance, so that it does not float over a slope


def stairwell(d, t, ox, oz):
    """9x9 shaft at (ox, oz): turns of stairs, two wide, from y=d.depth down to y=0; passage to the north.

    The passage ends at the edge of the template: a piece that starts inside another one's box would have to fit into it."""
    g = d.depth
    floor = t.mix(*d.floor)
    t.box(ox, 0, oz, ox + 8, g, oz + 8, d.walls(t))
    t.box(ox + 1, 1, oz + 1, ox + 7, g, oz + 7, "air")
    t.box(ox + 1, 0, oz + 1, ox + 7, 0, oz + 7, floor)
    t.box(ox + 3, 0, oz + 3, ox + 5, g, oz + 5, d.walls(t))
    for x in range(1, 6):  # floor of the building over the lower half of the turn
        for z in range(1, 8):
            if (x <= 2 or z >= 6) and not (3 <= x and z < 6):
                t.set(ox + x, g, oz + z, floor())
    legs = [  # both lanes of the first step, direction, ascending side, landing at the end
        (((3, 1), (3, 2)), (1, 0), "west", (6, 1)), (((6, 3), (7, 3)), (0, 1), "north", (6, 6)),
        (((5, 6), (5, 7)), (-1, 0), "east", (1, 6)), (((1, 5), (2, 5)), (0, -1), "south", (1, 1))]
    level = g
    for lanes, (sx, sz), up, (lx, lz) in legs * (g // TURN):
        for i in range(3):
            for x, z in lanes:
                X, Z = ox + x + sx * i, oz + z + sz * i
                t.set(X, level - i, Z, f"{d.brick}_stairs[facing={up}]")
                if level - i > 1:
                    t.set(X, level - i - 1, Z, d.bricks)
        level -= 3
        t.box(ox + lx, level, oz + lz, ox + lx + 1, level, oz + lz + 1, floor)
    assert level == 0
    for top in range(g, 0, -TURN):
        for x, y, z in ((4, top - 1, 3), (5, top - 4, 4), (4, top - 7, 5), (3, top - 8, 4)):  # lights in niches of the core
            t.set(ox + x, y, oz + z, "air")
            d.light(t, ox + x, y, oz + z)
    t.box(ox + 1, 0, 0, ox + 5, 4, oz, d.walls(t))
    t.box(ox + 2, 1, 0, ox + 4, 3, oz, "air")
    t.box(ox + 2, 0, 0, ox + 4, 0, oz, floor)
    d.exit(t, "north", ox + 3, 0, "hall")


def easy_entrance(d, seed):
    """A small overgrown chapel with a graveyard and warm lanterns."""
    g = SURFACE
    t = Template(17, g + 13, 17, seed)
    x0, x1, z0, z1 = 4, 12, 3, 11
    stairwell(d, t, x0, z0)
    grass = t.mix("grass_block[snowy=false]", 5, "coarse_dirt", 1, "moss_block", 1)
    for x in range(17):
        for z in range(17):
            if not (x0 <= x <= x1 and z0 <= z <= z1) and (0 < x < 16 and 0 < z < 16 or t.chance(0.6)):
                t.box(x, g - BASE, z, x, g - 1, z, "dirt")
                t.set(x, g, z, grass())
                t.box(x, g + 1, z, x, g + 3, z, "air")
    wall = t.mix("stone_bricks", 5, "mossy_stone_bricks", 3, "cracked_stone_bricks", 2)
    t.box(x0, g + 1, z0, x1, g + 5, z1, wall)
    t.box(x0 + 1, g + 1, z0 + 1, x1 - 1, g + 5, z1 - 1, "air")
    mx = 8
    for i in range(6):  # gable roof along z with a hole
        y = g + 5 + i
        for z in range(z0 - 1, z1 + 2):
            for x in range(x0 + i, x1 - i + 1):
                if z in (z0, z1):
                    t.set(x, y, z, wall())
                elif z0 < z < z1 and x0 < x < x1:
                    t.set(x, y, z, "air")
            if 3 <= i and z0 + 1 <= z <= z0 + 3:
                continue
            if i == 5:
                t.set(mx, y, z, "dark_oak_slab")
                continue
            t.set(x0 - 1 + i, y, z, "dark_oak_stairs[facing=east]")
            if i != 1 or z not in (z0 + 5, z0 - 1):
                t.set(x1 + 1 - i, y, z, "dark_oak_stairs[facing=west]")
    for z in (z0 + 4, z1 - 1):
        t.box(x0 + 1, g + 5, z, x1 - 1, g + 5, z, "stripped_spruce_log[axis=x]")
    t.lantern(mx, g + 4, z0 + 4, True)
    for z in (z0, z0 + 4, z1):  # buttresses
        for x, f in ((x0 - 1, "east"), (x1 + 1, "west")):
            t.box(x, g + 1, z, x, g + 3, z, wall)
            t.set(x, g + 4, z, f"stone_brick_stairs[facing={f}]")
    # Portal and rose window in the south, barred windows at the sides
    t.box(mx - 1, g + 1, z1, mx + 1, g + 3, z1, "air")
    t.set(mx - 1, g + 3, z1, "stone_brick_stairs[facing=west,half=top]")
    t.set(mx + 1, g + 3, z1, "stone_brick_stairs[facing=east,half=top]")
    for x in (mx - 2, mx + 2):
        t.box(x, g + 1, z1 + 1, x, g + 2, z1 + 1, "stone_brick_wall")
        t.lantern(x, g + 3, z1 + 1)
    t.set(mx, g + 6, z1, "orange_stained_glass")
    for x, y in ((mx - 1, g + 6), (mx + 1, g + 6), (mx, g + 7)):
        t.set(x, y, z1, "yellow_stained_glass")
    for z in (z0 + 2, z0 + 6):
        for x in (x0, x1):
            t.box(x, g + 2, z, x, g + 3, z, "iron_bars")
    path = t.mix("cobblestone", 2, "mossy_cobblestone", 2, "gravel", 2)
    for z in range(z1 + 1, 17):
        for x in (mx - 1, mx, mx + 1):
            if t.chance(0.85):
                t.set(x, g, z, path())
    for x, z in ((1, 5), (1, 9), (2, 13), (15, 4), (14, 8), (15, 12), (13, 14), (4, 14)):  # graves
        t.set(x, g, z, "podzol[snowy=false]")
        t.set(x, g, z + 1, "podzol[snowy=false]")
        t.set(x, g + 1, z, t.rng.choice(["mossy_cobblestone_wall", "cobblestone_wall", "stone_brick_wall", "chiseled_stone_bricks"]))
        if t.chance(0.5):
            t.set(x, g + 1, z + 1, t.rng.choice(["poppy", "azure_bluet", "oxeye_daisy"]))
    for x in range(1, 16):  # broken fence
        for z in (0, 16):
            if t.chance(0.6) and abs(x - mx) > 2 and t.get(x, g, z):
                t.set(x, g + 1, z, "iron_bars")
    greenery(t, "oak", g + 1, 0.2)
    vines(t, PALS["moss"], 0.12)
    return t


def hard_entrance(d, seed):
    """A burnt black keep with broken spires, soul fire and skulls."""
    g = SURFACE
    t = Template(19, g + 20, 19, seed)
    ox = oz = 5
    stairwell(d, t, ox, oz)
    scorched = t.mix("blackstone", 3, "cobbled_deepslate", 3, "gravel", 2, "coarse_dirt", 3, "magma_block", 0.5, "soul_soil", 2)
    for x in range(19):
        for z in range(19):
            if not (ox <= x <= ox + 8 and oz <= z <= oz + 8) and math.hypot(x - 9, z - 9) + t.rng.uniform(-1, 1) < 9.5:
                t.box(x, g - BASE, z, x, g - 1, z, "cobbled_deepslate")
                t.set(x, g, z, scorched())
                t.box(x, g + 1, z, x, g + 4, z, "air")
    wall = t.mix("deepslate_bricks", 5, "polished_blackstone_bricks", 3, "cracked_deepslate_bricks", 2, "deepslate_tiles", 1)
    x0, x1, z0, z1 = 4, 14, 4, 14  # keep around the shaft
    t.box(x0, g + 1, z0, x1, g + 9, z1, "air")
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                h = 9 + round(2.5 * math.sin(x * 0.9 + z * 0.6)) + t.rng.randint(-1, 1) - 4 * (x > ox + 5 and z > oz + 4)
                t.box(x, g, z, x, g + h, z, wall)
                if t.chance(0.5):
                    t.set(x, g + h + 1, z, "deepslate_brick_slab" if t.chance(0.5) else "deepslate_brick_wall")
    for (cx, cz), h in (((x0, z0), 17), ((x1, z0), 13), ((x0, z1), 14), ((x1, z1), 6)):  # corner towers with spires
        for x in range(cx - 1, cx + 2):
            for z in range(cz - 1, cz + 2):
                corner = abs(x - cx) + abs(z - cz) == 2
                top = h - 3 * corner - t.rng.randint(0, 1)
                t.box(x, g - 2, z, x, g + top, z, wall)
                if corner:
                    t.set(x, g + top + 1, z, "polished_blackstone_brick_wall")
        t.box(cx, g + h, cz, cx, g + h + 1, cz, "polished_blackstone_brick_wall")
        if h > 10:
            for k, (dx, dz) in DIRS.items():
                if t.free(cx + dx * 2, g + h - 5, cz + dz * 2):
                    t.set(cx + dx * 2, g + h - 5, cz + dz * 2, f"polished_blackstone_brick_stairs[facing={OPP[k]},half=top]")
    for k in (3, 5, 7):  # buttresses, barred slits between them
        for x, z, f in ((x0 - 1, z0 + k, "east"), (x1 + 1, z0 + k, "west"), (x0 + k, z0 - 1, "south")):
            if k == 5:
                t.box(x + DIRS[f][0], g + 3, z + DIRS[f][1], x + DIRS[f][0], g + 5, z + DIRS[f][1], "iron_bars")
            else:
                t.box(x, g + 1, z, x, g + 4, z, wall)
                t.set(x, g + 5, z, f"deepslate_brick_stairs[facing={f}]")
    # Gate: tall arch with chains, skulls and bowls of soul fire
    mx = 8
    t.box(mx - 1, g + 1, z1, mx + 1, g + 5, z1, "air")
    t.set(mx - 1, g + 5, z1, "polished_blackstone_brick_stairs[facing=west,half=top]")
    t.set(mx + 1, g + 5, z1, "polished_blackstone_brick_stairs[facing=east,half=top]")
    t.box(mx - 1, g + 6, z1, mx + 1, g + 7, z1, "polished_blackstone_bricks")
    t.set(mx, g + 7, z1, "chiseled_polished_blackstone")
    for x in (mx - 1, mx + 1):
        t.set(x, g + 4, z1, "iron_chain[axis=y,waterlogged=false]")
        t.skull(x, g + 6, z1 + 1, "skeleton_wall_skull[facing=south,powered=false]")
    t.skull(mx, g + 6, z1 + 1, "wither_skeleton_wall_skull[facing=south,powered=false]")
    for x in (mx - 2, mx + 2):
        t.set(x, g, z1 + 2, "blackstone")
        t.set(x, g + 1, z1 + 2, "polished_blackstone_brick_wall")
        t.set(x, g + 2, z1 + 2, "chiseled_polished_blackstone")
        t.set(x, g + 3, z1 + 2, "soul_campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]")
    t.box(mx - 1, g, z1 + 1, mx + 1, g, 17, t.mix("polished_blackstone_bricks", 3, "cracked_polished_blackstone_bricks", 2, "blackstone", 2))
    # Inside: railing around the core, gibbet, bones
    t.box(ox + 3, g + 1, oz + 3, ox + 5, g + 1, oz + 5, "deepslate_brick_wall")
    t.box(ox + 5, g + 9, oz, ox + 5, g + 9, oz + 1, "deepslate_bricks")
    t.box(ox + 5, g + 6, oz + 1, ox + 5, g + 8, oz + 1, "iron_chain[axis=y,waterlogged=false]")
    d.light(t, ox + 5, g + 5, oz + 1, True)
    t.set(ox + 1, g + 1, oz + 7, "bone_block[axis=x]")
    t.skull(ox + 1, g + 2, oz + 7, "skeleton_skull[powered=false,rotation=6]")
    for x, z in ((16, 13), (15, 16), (17, 10), (13, 17), (12, 16), (2, 16), (16, 6)):  # fallen blocks
        if t.get(x, g, z) and t.free(x, g + 1, z):
            t.set(x, g + 1, z, wall())
            if t.chance(0.5):
                t.set(x, g + 2, z, "deepslate_brick_slab")
    for x, z, h in ((3, 16, 3), (13, 16, 2), (1, 11, 3), (17, 8, 3)):  # stakes
        if t.get(x, g, z):
            t.box(x, g + 1, z, x, g + h, z, "dark_oak_fence")
            t.skull(x, g + h + 1, z, "skeleton_skull[powered=false,rotation=0]")
    return t


def hall(d, seed):
    t = Template(13, 9, 13, seed)
    t.shell(0, 0, 0, 12, 8, 12, d.walls(t), t.mix(*d.floor))
    for x in (3, 9):
        for z in (3, 9):
            t.box(x, 2, z, x, 7, z, d.pillar)
            t.set(x, 1, z, d.accent)
            for k, (dx, dz) in DIRS.items():
                t.set(x + dx, 7, z + dz, f"{d.brick}_stairs[facing={OPP[k]},half=top]")
                if t.chance(0.7):
                    t.set(x + dx, 1, z + dz, f"{d.brick}_stairs[facing={OPP[k]}]")
    for i in range(1, 12):  # cornice
        for x, z, f in ((i, 1, "north"), (i, 11, "south"), (1, i, "west"), (11, i, "east")):
            if t.free(x, 7, z):
                t.set(x, 7, z, f"{d.brick}_stairs[facing={f},half=top]")
    rim, middle = d.rim
    t.box(5, 0, 5, 7, 0, 7, middle)
    for x, z, f in ((5, 6, "east"), (7, 6, "west"), (6, 5, "south"), (6, 7, "north")):
        t.set(x, 1, z, f"{rim}_stairs[facing={f}]")
    if d.hard:
        t.spawner(1, 1, 1, d.mob("skeleton"), d.archer, True)
        t.spawner(11, 1, 11, d.mob("zombie"), d.fighter, True)
    else:
        t.barrel(11, 1, 1, "south", f"dungeon_{d.loot}")
    t.trial_spawner(6, 1, 6, f"dungeon_{d.id}", d.tier > 1)
    t.box(6, 6, 6, 6, 7, 6, "iron_chain[axis=y,waterlogged=false]")
    d.light(t, 6, 5, 6, True)
    d.entry(t, 6, 12)
    d.exit(t, "west", 0, 6, "corridor")
    d.exit(t, "east", 12, 6, "corridor")
    d.exit(t, "north", 6, 0, "way_to_treasure")
    d.webs(t, 0.06)
    return t


def corridor(d, seed, kind, out):
    length = 11
    f = 3 if kind == "pit" else 0  # floor level: the pit needs room below it
    t = Template(5, f + 5, length, seed)
    t.shell(0, f, 0, 4, f + 4, length - 1, d.walls(t), t.mix(*d.floor))
    for z in (2, 5, 8):  # ribs
        t.set(1, f + 3, z, f"{d.brick}_stairs[facing=west,half=top]")
        t.set(3, f + 3, z, f"{d.brick}_stairs[facing=east,half=top]")
        t.set(0, f + 1, z, d.accent)
        t.set(4, f + 1, z, d.accent)
    if kind == "pit":
        t.box(0, 0, 2, 4, 2, 8, d.walls(t))
        t.box(1, 1, 3, 3, 3, 7, "air")
        for x in (1, 2, 3):
            for z in range(3, 8):
                if (x, z) != (1, 7) and (d.hard or t.chance(0.6)):
                    t.set(x, 1, z, "pointed_dripstone[thickness=tip,vertical_direction=up,waterlogged=false]")
        t.box(1, 1, 7, 1, 3, 7, "ladder[facing=east,waterlogged=false]")  # way out
        for z in (3, 4, 6, 7):  # planks with a gap to jump
            if z != 6 or not d.hard:
                t.set(2, 3, z, f"{d.wood}_slab[type=top]")
    elif kind == "arrows":
        plate = "polished_blackstone_pressure_plate" if d.hard else "stone_pressure_plate"
        poison = {"components": {"minecraft:potion_contents": {"potion": "minecraft:poison"}}}
        for z, side in ((3, 0), (4, 4), (6, 0), (7, 4)) if d.hard else ((3, 0), (7, 4)):
            t.set(side, 1, z, f"dispenser[facing={'east' if side == 0 else 'west'},triggered=false]", {
                "id": "minecraft:dispenser", "Items": [
                    {"Slot": Byte(i), "id": f"minecraft:{'tipped_' if d.hard else ''}arrow", "count": 4, **(poison if d.hard else {})}
                    for i in range(3)]})
            t.set(1 if side == 0 else 3, 1, z, f"{plate}[powered=false]")
        t.skull(2, 1, 5, "skeleton_skull[powered=false,rotation=3]")
    elif kind == "rubble":
        for x, z in ((1, 4), (1, 5), (3, 6), (3, 7), (1, 8)):
            t.set(x, 1, z, t.rng.choice([d.rough, f"{d.brick}_slab", f"{d.brick}_stairs[facing=west]"]))
        for x, y, z in ((3, 3, 6), (2, 2, 4), (1, 2, 5)):
            t.set(x, y, z, "cobweb")
    else:
        d.light(t, 2, 3, 5, True)
        t.pot(1, 1, 3, "east")
    d.entry(t, 2, length - 1, f)
    d.exit(t, "north", 2, 0, out, f)
    d.webs(t, 0.03)
    return t


def room_crypt(d, seed):
    t = Template(11, 7, 11, seed)
    t.shell(0, 0, 0, 10, 6, 10, d.walls(t), t.mix(*d.floor))
    for z in (2, 5, 8):  # sarcophagi, some open
        for x, s, up in ((1, 1, "west"), (9, -1, "east")):
            t.set(x, 1, z, d.accent)
            t.set(x, 2, z, f"{d.brick}_slab")
            if t.chance(0.6):
                t.set(x + s, 1, z, d.bricks)
                t.set(x + s, 2, z, f"{d.brick}_slab")
            else:
                t.set(x + s, 1, z, f"{d.brick}_stairs[facing={up}]")
    for x, z in ((1, 3), (9, 3), (1, 7), (9, 7)):
        t.set(x, 1, z, f"{'black_' if d.hard else ''}candle[candles=3,lit=true,waterlogged=false]")
    t.set(5, 0, 5, d.accent)
    for x in (2, 5, 8):
        t.box(x, 5, 1, x, 5, 9, f"{d.wood}_log[axis=z]")
    if d.hard:
        t.spawner(5, 1, 5, d.mob("zombie"), d.fighter, True)
        t.spawner(5, 1, 1, d.mob("wither_skeleton"), None, True)
        t.chest(1, 1, 1, "south", "dungeon_hard")
    else:
        t.spawner(5, 1, 5, d.mob("zombie"), d.fighter)
    t.chest(9, 1, 1, "south", f"dungeon_{d.loot}")
    d.light(t, 2, 4, 5, True)
    d.entry(t, 5, 10)
    d.webs(t, 0.08)
    return t


def room_library(d, seed):
    t = Template(13, 7, 11, seed)
    t.shell(0, 0, 0, 12, 6, 10, d.walls(t), t.mix(f"{d.wood}_planks", 5, d.rough, 1))
    empty = "chiseled_bookshelf[facing=south," + ",".join(f"slot_{i}_occupied=false" for i in range(6)) + "]"
    books = t.mix("bookshelf", 5, empty, 1, f"{d.wood}_planks", 1)
    for x in range(1, 12):
        if x in (4, 8):
            t.box(x, 1, 1, x, 5, 1, f"{d.wood}_log[axis=y]")
        else:
            t.box(x, 1, 1, x, 3 if t.chance(0.7) else 2, 1, books)
    for x in (3, 9):  # free-standing shelves, one of them broken
        t.box(x, 1, 4, x, 3, 6, books)
        t.set(x, 4, 4, f"{d.wood}_slab")
    t.set(9, 3, 6, "air")
    t.set(10, 1, 7, "bookshelf")
    t.set(6, 1, 3, "lectern[facing=south,has_book=false,powered=false]")
    t.set(5, 1, 3, "candle[candles=2,lit=true,waterlogged=false]")
    t.set(6, 0, 4, d.accent)
    if d.hard:
        t.spawner(1, 1, 8, d.mob("witch"), None, True)
        t.spawner(11, 1, 3, d.mob("skeleton"), d.archer, True)
        t.set(7, 1, 3, "enchanting_table", {"id": "minecraft:enchanting_table"})
    else:
        t.spawner(6, 1, 6, d.mob("skeleton"), d.archer)
    t.chest(11, 1, 5, "west", f"dungeon_{d.loot}")
    t.box(1, 5, 5, 11, 5, 5, f"{d.wood}_log[axis=x]")
    d.light(t, 5, 4, 5, True)
    d.light(t, 8, 4, 5, True)
    d.entry(t, 6, 10)
    d.webs(t, 0.08)
    return t


def room_den(d, seed):
    """Collapsed cave full of webs."""
    t = Template(11, 7, 11, seed)
    base = d.rock
    rock = t.mix(base, 5, d.rough, 3, "tuff", 2)
    t.shell(0, 0, 0, 10, 6, 10, rock, t.mix("gravel", 2, d.rough, 3, base, 3))
    for x in range(1, 10):
        for z in range(1, 10):
            r = math.hypot(x - 5, z - 5) + t.rng.uniform(-0.7, 0.7)
            if r > 5 and z < 8:
                t.box(x, 1, z, x, 5, z, rock)
            elif r > 3.8:
                t.set(x, 5, z, rock())
                if t.chance(0.35) and z < 8:
                    t.set(x, 1, z, rock())
            elif t.chance(0.14):
                t.set(x, t.rng.randint(1, 5), z, "cobweb")
    t.box(4, 1, 7, 6, 3, 9, "air")
    t.spawner(5, 1, 3, d.mob("cave_spider" if d.hard else "spider"), None, d.hard)
    if d.hard:
        t.spawner(7, 1, 6, d.mob("cave_spider"), None, True)
    for x, y, z in ((4, 1, 3), (6, 1, 3), (5, 1, 2), (5, 2, 3)):
        t.set(x, y, z, "cobweb")
    t.chest(3, 1, 4, "east", f"dungeon_{d.loot}")
    t.set(7, 1, 7, "bone_block[axis=x]")
    d.light(t, 3, 1, 6)
    d.entry(t, 5, 10)
    return t


def room_prison(d, seed):
    """Cells on both sides; the passage goes on."""
    t = Template(13, 6, 13, seed)
    t.shell(0, 0, 0, 12, 5, 12, d.walls(t), t.mix(*d.floor))
    for x in (4, 8):
        t.box(x, 1, 1, x, 3, 11, "iron_bars")
        t.box(x, 4, 1, x, 4, 11, d.bricks)
        for z in (4, 8):
            t.box(x, 1, z, x, 3, z, d.bricks)
    for z in (4, 8):
        t.box(1, 1, z, 3, 4, z, d.walls(t))
        t.box(9, 1, z, 11, 4, z, d.walls(t))
    for x, z, wide in ((4, 2, 0), (4, 6, 0), (8, 6, 0), (8, 10, 0), (4, 10, 1), (8, 2, 1)):  # open or broken cells
        t.box(x, 1, z, x, 2, z, "air")
        if wide:
            t.set(x, 1, z + 1, "air")
    for x, z in ((1, 1), (1, 7), (11, 5), (11, 11)):
        t.set(x, 1, z, "hay_block[axis=x]")
    t.skull(2, 1, 10, "skeleton_skull[powered=false,rotation=10]")
    for x, z in ((1, 5), (11, 3), (11, 9)):
        t.box(x, 3, z, x, 4, z, "iron_chain[axis=y,waterlogged=false]")
    if d.hard:
        t.spawner(2, 1, 6, d.mob("zombie"), d.fighter, True)
        t.spawner(10, 1, 2, d.mob("skeleton"), d.archer, True)
    else:
        t.spawner(2, 1, 6, d.mob("zombie"), d.fighter)
    t.chest(10, 1, 9, "south", f"dungeon_{d.loot}")
    t.set(1, 1, 11, "cauldron")
    d.light(t, 6, 4, 4, True)
    d.light(t, 6, 4, 9, True)
    d.entry(t, 6, 12)
    d.exit(t, "north", 6, 0, "corridor_end")
    d.webs(t, 0.05)
    return t


def treasure(d, seed):
    t = Template(15, 9, 13, seed)
    t.shell(0, 0, 0, 14, 8, 12, d.walls(t), t.mix(*d.floor))
    for x in (3, 11):
        t.box(x, 7, 1, x, 7, 11, d.bricks)
        for z in (3, 6, 9):
            t.box(x, 2, z, x, 6, z, d.pillar)
            t.set(x, 1, z, d.accent)
            t.set(x, 7, z, d.accent)
            for dx, f in ((-1, "east"), (1, "west")):
                t.set(x + dx, 7, z, f"{d.brick}_stairs[facing={f},half=top]")
    # Dais with the chests in the north
    t.box(4, 1, 1, 10, 1, 3, d.bricks)
    t.box(5, 1, 4, 9, 1, 4, f"{d.brick}_stairs[facing=north]")
    for x in (4, 10):
        t.set(x, 1, 4, d.accent)
        t.box(x, 2, 1, x, 5, 1, d.wall_block)
        d.light(t, x, 6, 1)
    for z in range(5, 12):
        for x in (6, 7, 8):
            if x == 7 or t.chance(0.75):
                t.set(x, 1, z, f"{d.carpet}_carpet")
    if d.hard:
        t.set(7, 2, 1, "chiseled_polished_blackstone")
        t.skull(7, 3, 1, "wither_skeleton_skull[powered=false,rotation=0]")
        # Trap: the plate powers the block below it, which lights the TNT under the dais.
        t.set(7, 2, 3, "polished_blackstone_pressure_plate[powered=false]")
        t.set(7, 0, 3, "tnt[unstable=false]")
        t.set(6, 0, 3, "tnt[unstable=false]")
        t.spawner(1, 1, 6, d.mob("wither_skeleton"), None, True)
        t.spawner(13, 1, 6, d.mob("zombie"), d.fighter, True)
        t.spawner(13, 1, 1, d.mob("skeleton"), d.archer, True)
        lamps = (5, 9)
    else:
        t.set(7, 2, 1, "chiseled_stone_bricks")
        t.set(7, 3, 1, "candle[candles=4,lit=true,waterlogged=false]")
        t.spawner(1, 1, 6, d.mob("zombie"), d.fighter)
        t.spawner(13, 1, 6, d.mob("skeleton"), d.archer)
        lamps = (7,)
    t.vault(7, 2, 2, d.id, f"dungeon_vault_{d.id}")
    for x in lamps:
        t.box(x, 6, 6, x, 7, 6, "iron_chain[axis=y,waterlogged=false]")
        d.light(t, x, 5, 6, True)
    for x, z in ((1, 11), (13, 11), (1, 1), (12, 10)):
        t.pot(x, 1, z)
    t.set(5, 2, 1, "gold_block" if d.hard else "raw_gold_block")
    d.entry(t, 7, 12)
    d.webs(t, 0.05)
    return t


def cap(d, seed):
    """Closes a passage that cannot go on: collapsed."""
    t = Template(5, 5, 3, seed)
    t.box(0, 0, 0, 4, 4, 2, t.mix(d.rough, 4, "gravel", 1, d.bricks, 2))
    t.box(1, 1, 2, 3, 3, 2, "air")
    t.set(1, 1, 2, f"{d.brick}_stairs[facing=west]")
    t.set(3, 1, 2, f"{d.brick}_slab")
    t.jigsaw(2, 1, 2, "south", f"{NS}:in", f"{NS}:out", "minecraft:empty")
    return t


def ground_disc(t, g, cx, cz, radius, mat, keep):
    """Ground around an entrance with a ragged edge; keep = the shaft (x0, z0, x1, z1)."""
    w, _, depth = t.size
    for x in range(w):
        for z in range(depth):
            if not (keep[0] <= x <= keep[2] and keep[1] <= z <= keep[3]) \
                    and math.hypot(x - cx, z - cz) + t.rng.uniform(-1, 1) < radius:
                t.box(x, g - BASE, z, x, g - 1, z, mat)
                t.set(x, g, z, mat())
                t.box(x, g + 1, z, x, g + 4, z, "air")


def tomb_entrance(d, seed):
    """A stepped pyramid, half buried, with two stone guardians."""
    g = d.depth
    t = Template(19, g + 13, 19, seed)
    c = 9
    stairwell(d, t, 5, 5)
    ground_disc(t, g, c, c, 10.5, t.mix("sandstone", 1), (5, 5, 13, 13))
    for x in range(19):
        for z in range(19):
            if t.get(x, g, z) == "sandstone" and not (5 <= x <= 13 and 5 <= z <= 13):
                t.set(x, g, z, "sand")
    stone = t.mix("sandstone", 4, "smooth_sandstone", 3, "cut_sandstone", 3)
    for i, half in enumerate((8, 8, 7, 7, 6, 6, 5, 4, 3, 2, 1)):
        y = g + 1 + i
        for x in range(c - half, c + half + 1):
            for z in range(c - half, c + half + 1):
                corner = abs(x - c) == half and abs(z - c) == half
                if not (corner and t.chance(0.7)):
                    t.set(x, y, z, "orange_terracotta" if i == 5 and max(abs(x - c), abs(z - c)) == half else stone())
        if i < 6:
            t.box(c - 4, y, c - 4, c + 4, y, c + 4, "air")
    t.set(c, g + 12, c, "gold_block")
    t.box(c - 1, g + 1, 14, c + 1, g + 3, 18, "air")  # passage
    t.box(c - 1, g, 14, c + 1, g, 18, "cut_sandstone")
    t.box(c - 2, g + 4, 17, c + 2, g + 4, 17, "chiseled_sandstone")
    t.set(c, g + 4, 17, "blue_terracotta")
    for x in (c - 4, c + 4):  # guardians
        t.box(x, g + 1, 18, x, g + 3, 18, "cut_sandstone")
        t.set(x, g + 4, 18, "carved_pumpkin[facing=south]")
        t.set(x, g + 5, 18, "gold_block")
    for x in (c - 4, c + 4):
        for z in (c - 4, c + 4):
            t.box(x, g + 1, z, x, g + 4, z, "chiseled_sandstone")
            t.lantern(x, g + 5, z)
    for x in (c - 2, c + 2):
        t.lantern(x, g + 1, 18)
    return t


def bog_entrance(d, seed):
    """A mangrove has grown through a round ruined temple."""
    g = d.depth
    t = Template(19, g + 18, 19, seed)
    c = 9
    stairwell(d, t, 5, 5)
    ground_disc(t, g, c, c, 10, t.mix("mud", 4, "moss_block", 3, "packed_mud", 2, "muddy_mangrove_roots[axis=y]", 2), (5, 5, 13, 13))
    wall = t.mix("mud_bricks", 6, "mossy_cobblestone", 2, "packed_mud", 2, "mossy_stone_bricks", 1)
    for x in range(19):
        for z in range(19):
            dist = math.hypot(x - c, z - c)
            if dist < 6.6:
                t.box(x, g + 1, z, x, g + 8, z, "air")
            elif dist < 7.7:
                angle = math.atan2(z - c, x - c)
                h = 5 + round(3 * math.sin(angle * 2 + 1)) + t.rng.randint(0, 1)
                t.box(x, g - 1, z, x, g + h, z, wall)
                if t.chance(0.4):
                    t.set(x, g + h + 1, z, "moss_carpet")
    for x, z in ((3, 3), (15, 3), (3, 15), (15, 15)):  # columns
        t.box(x, g - 2, z, x, g + 6, z, "mossy_stone_bricks")
        t.set(x, g + 7, z, "chiseled_stone_bricks")
        t.lantern(x, g + 8, z)
    t.box(c - 1, g + 1, 14, c + 1, g + 3, 17, "air")
    t.box(c - 2, g + 4, 16, c + 2, g + 4, 16, "mud_bricks")
    t.box(c - 1, g, 14, c + 1, g, 18, t.mix("mud_bricks", 3, "mossy_cobblestone", 2))
    # The tree stands on the core of the stairs
    t.box(c, g + 1, c, c, g + 12, c, "mangrove_log[axis=y]")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for y in range(1, 4 + (dx > 0)):
            t.set(c + dx, g + y, c + dz, "mangrove_roots[waterlogged=false]")
    for x in range(19):
        for z in range(19):
            for y in range(10, 16):
                if math.hypot(x - c, z - c, (y - 12) * 2.1) + t.rng.uniform(-0.8, 0.6) < 7 and t.free(x, g + y, z):
                    t.set(x, g + y, z, "mangrove_leaves")
    for (x, y, z), (name, _, _) in list(t.b.items()):  # hanging moss below the crown
        if name == "mangrove_leaves" and (x, y - 1, z) not in t.b and t.chance(0.3):
            n = t.rng.randint(1, 3)
            for i in range(1, n + 1):
                if t.free(x, y - i, z):
                    t.set(x, y - i, z, "pale_hanging_moss[tip=true]" if i == n else "pale_hanging_moss[tip=false]")
                else:
                    break
    vines(t, PALS["moss"], 0.25)
    return t


def frost_entrance(d, seed):
    """A dome of snow and ice between tall spikes."""
    g = d.depth
    t = Template(21, g + 17, 21, seed)
    c = 10
    stairwell(d, t, 6, 6)
    ground_disc(t, g, c, c, 10.5, t.mix("snow_block", 6, "packed_ice", 2, "blue_ice", 0.5), (6, 6, 14, 14))
    ice = t.mix("packed_ice", 4, "snow_block", 5, "blue_ice", 1)
    for x in range(21):
        for z in range(21):
            for y in range(1, 9):
                r = math.hypot(x - c, z - c, y - 0.5)
                if r < 6.7:
                    t.set(x, g + y, z, "air")
                elif r < 7.9:
                    t.set(x, g + y, z, ice())
    for k in range(9):  # spikes, none in front of the door
        a = math.pi / 2 + (k + 1) * 2 * math.pi / 10
        x, z = round(c + 8.7 * math.cos(a)), round(c + 8.7 * math.sin(a))
        h = t.rng.randint(6, 14)
        spike = t.mix("packed_ice", 5, "blue_ice", 2)
        t.box(x, g - 2, z, x, g + h, z, spike)
        for dx, dz in DIRS.values():
            if 0 <= x + dx < 21 and 0 <= z + dz < 21:
                t.box(x + dx, g - 2, z + dz, x + dx, g + h // 2 + t.rng.randint(-1, 1), z + dz, spike)
    t.box(c - 1, g + 1, 15, c + 1, g + 3, 20, "air")
    for x in (c - 2, c + 2):
        t.box(x, g + 1, 18, x, g + 3, 18, "packed_ice")
        d.light(t, x, g + 4, 18)
    t.box(c - 2, g + 4, 17, c + 2, g + 4, 17, "blue_ice")
    t.box(c - 1, g, 15, c + 1, g, 19, t.mix("tuff_bricks", 3, "packed_ice", 1))
    for dx, dz in ((-4, -4), (4, -4)):
        d.light(t, c + dx, g + 1, c + dz)
    return t


def nightmare_entrance(d, seed):
    """Black fangs around an open shaft."""
    g = d.depth
    t = Template(23, g + 17, 23, seed)
    c = 11
    stairwell(d, t, 7, 7)
    ground_disc(t, g, c, c, 11.5, t.mix("blackstone", 5, "sculk", 3, "obsidian", 1, "crying_obsidian", 0.4, "basalt[axis=y]", 2), (7, 7, 15, 15))
    fang = t.mix("polished_blackstone_bricks", 4, "blackstone", 3, "obsidian", 2, "crying_obsidian", 0.7)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        h = 15 if k in (5, 6) else t.rng.randint(8, 12)
        for y in range(-3, h + 1):  # leans inwards
            r = 9 - 3.2 * (max(y, 0) / h) ** 2
            x, z = c + r * math.cos(a), c + r * math.sin(a)
            wide = 1.5 * (1 - max(y, 0) / (h + 1)) + 0.35
            for px in range(math.floor(x - wide), math.ceil(x + wide) + 1):
                for pz in range(math.floor(z - wide), math.ceil(z + wide) + 1):
                    if math.hypot(px - x, pz - z) <= wide and 0 <= px < 23 and 0 <= pz < 23:
                        t.set(px, g + y, pz, fang())
    t.box(c - 1, g + 1, c - 1, c + 1, g + 1, c + 1, "polished_blackstone_bricks")
    t.set(c, g + 2, c, "soul_soil")
    t.set(c, g + 3, c, "soul_fire")
    for x in (c - 3, c + 3):
        t.box(x, g + 1, 20, x, g + 2, 20, "polished_blackstone_wall")
        t.set(x, g + 3, 20, "soul_campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]")
    return t


def room_pots(d, seed):
    """Tomb: urns and sand heaps to brush."""
    t = Template(13, 7, 11, seed)
    t.shell(0, 0, 0, 12, 6, 10, d.walls(t), t.mix(*d.floor))
    for x in (3, 9):
        for z in (3, 7):
            t.box(x, 1, z, x, 5, z, d.pillar)
    for z in range(1, 10):
        for x, f in ((1, "east"), (11, "west")):
            if t.chance(0.6):
                t.pot(x, 1, z, f)
    for x, z in ((4, 2), (5, 1), (7, 1), (8, 2), (5, 5), (7, 6)):
        t.set(x, 1, z, "suspicious_sand[dusted=0]", {"id": "minecraft:brushable_block", "LootTable": f"{NS}:archaeology/dungeon_tomb"})
    for x, z in ((4, 1), (8, 1), (6, 5), (5, 6)):
        t.set(x, 1, z, "sand")
    t.box(5, 1, 3, 7, 1, 3, "chiseled_sandstone")
    t.set(6, 2, 3, "gold_block")
    t.spawner(6, 1, 4, d.mob("zombie"), d.fighter)
    t.chest(6, 1, 1, "south", f"dungeon_{d.loot}")
    d.light(t, 6, 5, 5, True)
    d.entry(t, 6, 10)
    return t


def room_pool(d, seed):
    """Bog: a flooded shrine, the chest stands on an island."""
    t = Template(13, 8, 13, seed)
    t.shell(0, 0, 0, 12, 7, 12, d.walls(t), "mud")
    t.box(1, 1, 1, 11, 1, 11, t.mix(*d.floor))
    for x in range(2, 11):
        for z in range(2, 10):
            if not (5 <= x <= 7 and 3 <= z <= 5):
                t.set(x, 1, z, "water[level=0]")
                if t.chance(0.12):
                    t.set(x, 2, z, "lily_pad")
    for z in (6, 8):
        t.set(6, 1, z, "mud_bricks")
        t.set(6, 2, z, "air")
    for x in (2, 10):
        for z in (2, 9):
            t.box(x, 1, z, x, 6, z, d.pillar)
            t.box(x, 2, z, x, 3, z, "mangrove_roots[waterlogged=false]")
    t.chest(6, 2, 4, "south", f"dungeon_{d.loot}")
    t.spawner(5, 2, 3, "drowned", d.fighter)
    t.spawner(11, 2, 1, d.mob("skeleton"), d.archer)
    d.light(t, 6, 6, 6, True)
    d.entry(t, 6, 12, 1)
    d.webs(t, 0.05)
    return t


def room_ice(d, seed):
    """Frost: a slippery floor with drifts of powder snow, two blocks deep."""
    t = Template(13, 8, 13, seed)
    t.shell(0, 0, 0, 12, 7, 12, d.walls(t), "packed_ice")
    t.box(1, 1, 1, 11, 1, 11, t.mix("packed_ice", 5, "blue_ice", 2, "snow_block", 1))
    for cx, cz in ((3, 8), (8, 6), (4, 4), (9, 10)):
        for x in range(cx - 1, cx + 2):
            for z in range(cz - 1, cz + 2):
                if abs(x - cx) + abs(z - cz) < 2 or t.chance(0.4):
                    t.box(x, 0 if abs(x - cx) + abs(z - cz) < 2 else 1, z, x, 1, z, "powder_snow")
    for x, z in ((2, 2), (10, 2), (6, 5), (2, 11), (11, 8)):
        t.box(x, 1, z, x, t.rng.randint(4, 6), z, t.mix("packed_ice", 3, "blue_ice", 1))
    t.spawner(3, 2, 1, d.mob("skeleton"), d.archer, True)
    t.spawner(9, 2, 1, d.mob("skeleton"), d.archer, True)
    t.chest(6, 2, 1, "south", f"dungeon_{d.loot}")
    d.light(t, 4, 6, 7, True)
    d.light(t, 8, 6, 4, True)
    d.entry(t, 6, 12, 1)
    return t


def door_way(t, g, x, z0, z1, mat, high=3):
    """The way in from the south at ground level: three wide, clear, paved."""
    t.box(x - 1, g + 1, z0, x + 1, g + high, z1, "air")
    t.box(x - 1, g, z0, x + 1, g, z1, mat)


def mine_entrance(d, seed):
    """An old pit: winding tower over the shaft, rails, heaps of rubble."""
    g = d.depth
    t = Template(19, g + 20, 19, seed)
    c = 9
    stairwell(d, t, 5, 5)
    ground_disc(t, g, c, c, 10.5, t.mix("gravel", 3, "coarse_dirt", 5, "stone", 2, "cobblestone", 1), (5, 5, 13, 13))
    for i in range(4, 15):  # low wall around the pit
        for x, z in ((i, 4), (4, i), (14, i), (i, 14)):
            t.box(x, g - 1, z, x, g, z, "cobblestone")
            t.set(x, g + 1, z, "mossy_cobblestone" if t.chance(0.3) else "cobblestone")
            if t.chance(0.8):
                t.set(x, g + 2, z, "spruce_fence")
    off = 6
    for y in range(1, 15):  # four legs lean towards each other
        last, off = off, round(6 - 4 * y / 14)
        for sx in (-1, 1):
            for sz in (-1, 1):
                t.set(c + sx * off, g + y, c + sz * off, "spruce_log[axis=y]")
                if off != last:  # no gap where the legs step inwards
                    t.set(c + sx * last, g + y, c + sz * off, "spruce_log[axis=x]")
                    t.set(c + sx * last, g + y, c + sz * last, "spruce_log[axis=y]")
        if y in (6, 11):
            for i in range(-off + 1, off):
                t.set(c + i, g + y, c - off, "stripped_spruce_log[axis=x]")
                t.set(c + i, g + y, c + off, "stripped_spruce_log[axis=x]")
                t.set(c - off, g + y, c + i, "stripped_spruce_log[axis=z]")
                t.set(c + off, g + y, c + i, "stripped_spruce_log[axis=z]")
    t.box(c - 2, g + 14, c - 2, c + 2, g + 14, c + 2, "spruce_slab[type=top]")
    for x in range(-3, 4):  # wheel
        for y in range(-3, 4):
            r = math.hypot(x, y)
            if 2.4 < r < 3.5 or r < 0.5 or (x == 0 or y == 0) and r < 3:
                t.set(c + x, g + 16 + y, c, "stripped_dark_oak_wood[axis=y]" if r > 2.4 else "dark_oak_fence" if r else "iron_block")
    t.box(c, g + 4, c, c, g + 12, c, "iron_chain[axis=y,waterlogged=false]")
    t.set(c, g + 3, c, "cauldron")
    door_way(t, g, c, 14, 18, t.mix("gravel", 3, "cobblestone", 1))
    for z in range(14, 19):
        t.set(c, g + 1, z, "rail[shape=north_south,waterlogged=false]")
    for x in (c - 2, c + 2):
        t.box(x, g + 1, 15, x, g + 3, 15, "spruce_log[axis=y]")
        t.lantern(x, g + 4, 15)
    t.box(c - 2, g + 4, 14, c + 2, g + 4, 14, "spruce_log[axis=x]")
    for cx, cz, r in ((2, 13, 2.4), (16, 12, 2.6), (15, 3, 1.8)):  # heaps
        for x in range(cx - 2, cx + 3):
            for z in range(cz - 2, cz + 3):
                h = round(r - math.hypot(x - cx, z - cz) + t.rng.uniform(-0.3, 0.3))
                if h > 0 and 0 <= x < 19 and t.get(x, g, z) and t.free(x, g + 1, z):
                    t.box(x, g + 1, z, x, g + h, z, t.mix("cobblestone", 4, "stone", 3, "gravel", 0.1, "coal_ore", 1))
    t.barrel(3, g + 1, 16, "up")
    t.barrel(4, g + 1, 16, "south")
    return t


def cellar_entrance(d, seed):
    """Bandits camp in a burnt-out house; its cellar goes deeper than it should."""
    g = d.depth
    t = Template(25, g + 9, 23, seed)
    c = 12
    stairwell(d, t, 8, 4)
    ground_disc(t, g, c, 12, 12, t.mix("grass_block[snowy=false]", 4, "coarse_dirt", 4, "podzol[snowy=false]", 1), (8, 4, 16, 12))
    for x in range(8, 17):
        for z in range(4, 13):  # nothing hangs into the house
            t.box(x, g + 1, z, x, g + 6, z, "air")
    wall = t.mix("bricks", 5, "cobblestone", 3, "mossy_cobblestone", 2, "granite", 1)
    for x in range(7, 18):
        for z in range(3, 14):
            if x in (7, 17) or z in (3, 13):
                h = max(1, round(3.4 + 1.8 * math.sin(x * 0.8 + z * 0.5)) - (2 if x > 14 and z > 8 else 0))
                t.box(x, g - 2, z, x, g + h, z, wall)
                if t.chance(0.25):
                    t.set(x, g + h + 1, z, "brick_slab")
    for x, z in ((7, 3), (17, 3), (7, 13)):
        t.box(x, g + 1, z, x, g + 6, z, "dark_oak_log[axis=y]")
    t.box(8, g + 6, 3, 13, g + 6, 3, "dark_oak_log[axis=x]")  # charred beams
    t.box(7, g + 6, 4, 7, g + 6, 9, "dark_oak_log[axis=z]")
    for x in range(8, 13):
        t.set(x, g + 6, 4, "dark_oak_slab[type=top]")
        if x < 11:
            t.set(x, g + 6, 5, "dark_oak_slab[type=top]")
    t.lantern(9, g + 5, 4, True)
    door_way(t, g, c, 13, 14, t.mix("coarse_dirt", 2, "cobblestone", 1))
    t.box(c - 2, g + 4, 13, c + 2, g + 4, 13, "dark_oak_log[axis=x]")
    for x in (c - 2, c + 2):
        t.box(x, g + 1, 13, x, g + 3, 13, wall)
    for x0, color in ((2, "red"), (18, "brown")):  # tents
        for z in range(12, 17):
            for i in range(3):
                for x in {x0 + i, x0 + 4 - i}:
                    t.set(x, g + 1 + i, z, f"{'white' if z % 2 else color}_wool")
        t.set(x0 + 2, g + 1, 13, "hay_block[axis=x]")
        t.set(x0 + 2, g + 1, 14, f"{color}_carpet")
        t.set(x0 + 2, g + 1, 15, f"{color}_carpet")
    t.set(c - 3, g + 1, 18, "campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]")
    for x, z, a in ((c - 5, 18, "z"), (c - 3, 20, "x")):
        t.set(x, g + 1, z, f"stripped_oak_log[axis={a}]")
    t.box(c + 4, g + 1, 18, c + 4, g + 2, 18, "dark_oak_fence")  # wanted board
    t.box(c + 3, g + 3, 18, c + 5, g + 3, 18, "dark_oak_planks")
    t.set(c + 7, g + 1, 19, "hay_block[axis=y]")
    t.set(c + 7, g + 2, 19, "target[power=0]")
    for x, y in ((18, 1), (18, 2), (19, 1)):
        t.barrel(x, g + y, 10, "south" if y == 1 else "up")
    greenery(t, "oak", g + 1, 0.12)
    vines(t, PALS["moss"], 0.15)
    return t


def nest_entrance(d, seed):
    """A dead giant tree, hollow and full of webs."""
    g = d.depth
    t = Template(23, g + 21, 23, seed)
    c = 11
    stairwell(d, t, 7, 7)
    ground_disc(t, g, c, c, 11, t.mix("podzol[snowy=false]", 4, "coarse_dirt", 2, "moss_block", 2, "rooted_dirt", 1), (7, 7, 15, 15))
    bark = t.mix("dark_oak_wood[axis=y]", 8, "stripped_dark_oak_wood[axis=y]", 1, "moss_block", 0.7)
    for x in range(23):
        for z in range(23):
            r, a = math.hypot(x - c, z - c), math.atan2(z - c, x - c)
            top = 14 + round(4 * math.sin(a * 2 + 0.6) + 2 * math.sin(a * 5))
            for y in range(-1, top + 1):
                inner = 6.3 - max(0, y - 4) * 0.17
                outer = inner + 1.5 + max(0, 3 - y) * 0.45 * (math.sin(a * 7) > 0)
                if inner <= r < outer:
                    t.set(x, g + y, z, bark())
                elif r < inner and y > 0:
                    t.set(x, g + y, z, "air")
    for k in range(7):  # roots, none in front of the door
        a = math.pi / 2 + (k + 1) * 2 * math.pi / 8
        for i in range(7):
            r = 7.5 + i * 0.6
            x, z, h = round(c + r * math.cos(a + i * 0.05)), round(c + r * math.sin(a + i * 0.05)), max(1, 4 - round(i * 0.7))
            if 0 <= x < 23 and 0 <= z < 23:
                t.box(x, g - 2, z, x, g + h, z, bark)
    for a, y0, n in ((0.4, 11, 5), (3.6, 9, 4), (4.9, 13, 5)):  # bare branches
        for i in range(n):
            x, y, z = round(c + (6 + i) * math.cos(a)), g + y0 + i // 2, round(c + (6 + i) * math.sin(a))
            if 0 <= x < 23 and 0 <= z < 23:
                t.set(x, y, z, "dark_oak_wood[axis=y]")
                if i > 1 and t.free(x, y - 1, z):
                    t.set(x, y - 1, z, "cobweb")
    door_way(t, g, c, 16, 21, t.mix("rooted_dirt", 2, "coarse_dirt", 2, "moss_block", 1))
    for x in (c - 2, c + 2):
        t.box(x, g + 1, 18, x, g + 3, 18, "dark_oak_wood[axis=y]")
    t.box(c - 2, g + 4, 18, c + 2, g + 4, 18, "dark_oak_wood[axis=x]")
    for x, y in ((c - 1, 3), (c + 1, 3), (c + 1, 2)):
        t.set(x, g + y, 18, "cobweb")
    for (x, y, z), (name, _, _) in list(t.b.items()):  # webs inside the trunk, above the head
        if name == "air" and y > g + 3 and math.hypot(x - c, z - c) < 7 and t.chance(0.05):
            t.set(x, y, z, "cobweb")
    t.lantern(c, g + 1, c)
    greenery(t, "moss", g + 1, 0.2)
    vines(t, PALS["moss"], 0.05)
    return t


def copper_entrance(d, seed):
    """An observatory with a green copper dome and a telescope."""
    g = d.depth
    t = Template(21, g + 19, 21, seed)
    c = 10
    stairwell(d, t, 6, 6)
    ground_disc(t, g, c, c, 10.5, t.mix("tuff_bricks", 3, "polished_tuff", 3, "tuff", 2, "grass_block[snowy=false]", 1), (6, 6, 14, 14))
    dome = t.mix("waxed_oxidized_cut_copper", 6, "waxed_weathered_cut_copper", 2, "waxed_oxidized_copper", 2)
    for x in range(21):
        for z in range(21):
            r = math.hypot(x - c, z - c)
            if r < 6.6:
                t.box(x, g + 1, z, x, g + 6, z, "air")
            elif r < 7.8:
                t.box(x, g - 1, z, x, g + 5, z, t.mix("tuff_bricks", 5, "polished_tuff", 2))
                t.set(x, g + 6, z, "waxed_cut_copper")
            for y in range(1, 10):
                far = math.hypot(x - c, z - c, y * 0.95)
                slit = abs(x - c) <= 1 and z > c - 1 and y > 1
                if far < 7.9:
                    t.set(x, g + 6 + y, z, dome() if far >= 6.7 and not slit else "air")
    for k in range(8):  # ribs
        a = math.pi / 8 + k * math.pi / 4
        x, z = round(c + 7.6 * math.cos(a)), round(c + 7.6 * math.sin(a))
        t.box(x, g - 1, z, x, g + 6, z, "waxed_copper_block")
        t.set(x, g + 3, z, "waxed_copper_bulb[lit=true,powered=false]")
    for x, z in ((c - 7, c), (c + 7, c), (c, c - 7)):
        t.box(x, g + 2, z, x, g + 4, z, "glass")
    # Telescope on the core of the stairs, looks out through the slit
    t.box(c, g + 1, c, c, g + 4, c, "waxed_chiseled_copper")
    for i in range(-2, 8):
        x, y, z = c, g + 6 + round(i * 0.8), c + i
        t.set(x, y, z, "waxed_copper_block" if i < 5 else "waxed_cut_copper")
        t.set(x, y + 1, z, "waxed_copper_block" if i < 5 else "tinted_glass")
    door_way(t, g, c, 15, 19, t.mix("polished_tuff", 2, "tuff_bricks", 2))
    for x in (c - 2, c + 2):
        t.box(x, g + 1, 18, x, g + 3, 18, "tuff_brick_wall")
        t.set(x, g + 4, 18, "waxed_copper_bulb[lit=true,powered=false]")
    t.box(c - 2, g + 4, 17, c + 2, g + 4, 17, "waxed_cut_copper")
    return t


def cult_entrance(d, seed):
    """Black stones around a red altar."""
    g = d.depth
    t = Template(23, g + 17, 23, seed)
    c = 11
    stairwell(d, t, 7, 7)
    ground_disc(t, g, c, c, 11.3, t.mix("blackstone", 3, "red_nether_bricks", 2, "nether_bricks", 2, "coarse_dirt", 2), (7, 7, 15, 15))
    stone = t.mix("polished_blackstone", 5, "blackstone", 3, "polished_blackstone_bricks", 2)
    tops = []
    for k in range(10):  # none in the south
        a = math.pi / 2 + (k + 0.5) * 2 * math.pi / 10
        x, z = round(c + 9 * math.cos(a)), round(c + 9 * math.sin(a))
        h = 11 if k in (4, 5) else 8 if k in (3, 6) else t.rng.randint(5, 7)
        t.box(x, g - 3, z, x, g + h, z, stone)
        side = (1, 0) if abs(math.sin(a)) > 0.7 else (0, 1)
        if 0 <= x + side[0] < 23 and 0 <= z + side[1] < 23:
            t.box(x + side[0], g - 3, z + side[1], x + side[0], g + h - t.rng.randint(0, 1), z + side[1], stone)
        t.set(x, g + h // 2 + 1, z, "red_nether_bricks")
        t.set(x, g + h // 2 + 2, z, "red_stained_glass")
        tops.append((x, h, z))
    (x0, h0, z0), (x1, _, z1) = tops[4], tops[5]
    t.box(min(x0, x1) - 1, g + h0 + 1, min(z0, z1), max(x0, x1) + 2, g + h0 + 1, max(z0, z1), "red_nether_bricks")
    t.box(min(x0, x1), g + h0 + 2, z0, max(x0, x1) + 1, g + h0 + 2, z0, "nether_brick_wall")
    t.box(c - 1, g + 1, c - 1, c + 1, g + 1, c + 1, "red_nether_bricks")
    t.set(c, g + 2, c, "campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]")
    for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        t.set(c + dx, g + 2, c + dz, f"red_candle[candles={t.rng.randint(2, 4)},lit=true,waterlogged=false]")
    for i in range(6, 17):  # curb around the shaft
        for x, z in ((i, 6), (6, i), (16, i), (i, 16)):
            t.set(x, g + 1, z, "nether_brick_wall" if (x + z) % 4 else "chiseled_nether_bricks")
            if not (x + z) % 4:
                t.set(x, g + 2, z, f"red_candle[candles={t.rng.randint(1, 4)},lit=true,waterlogged=false]")
    door_way(t, g, c, 16, 21, t.mix("red_nether_bricks", 3, "nether_bricks", 2))
    for x in (c - 2, c + 2):
        t.box(x, g + 1, 19, x, g + 4, 19, stone)
        t.set(x, g + 5, 19, "chiseled_nether_bricks")
        t.set(x, g + 6, 19, "campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]")
        t.set(x, g + 4, 20, "red_wall_banner[facing=south]", {"id": "minecraft:banner"})
    return t


def forge_entrance(d, seed):
    """A small volcano; the way in goes through its side."""
    g = d.depth
    t = Template(25, g + 15, 25, seed)
    c = 12
    stairwell(d, t, 8, 8)
    rock = t.mix("basalt[axis=y]", 4, "smooth_basalt", 3, "blackstone", 3, "tuff", 1)
    ground_disc(t, g, c, c, 12, rock, (8, 8, 16, 16))
    for x in range(25):
        for z in range(25):
            r, a = math.hypot(x - c, z - c), math.atan2(z - c, x - c)
            for y in range(1, 14):
                hollow = 6.6 if y <= 4 else 6.6 - (y - 4) * 1.4
                edge = 11.8 - y * 0.62 + 0.7 * math.sin(a * 6 + y * 0.3) + t.rng.uniform(-0.35, 0.35)
                if r < hollow:
                    t.set(x, g + y, z, "air")
                elif y == 13 and r < 2.6:
                    t.set(x, g + y, z, "air")
                elif y == 12 and r < 2.3:
                    t.set(x, g + y, z, "lava[level=0]")
                elif r < max(edge, 3.8):
                    streak = y > 2 and r > edge - 1.4 and math.sin(a * 5 + 0.8 * math.sin(y * 0.9)) > 0.93
                    t.set(x, g + y, z, "magma_block" if streak else rock())
    door_way(t, g, c, 16, 24, "polished_basalt[axis=z]")
    for z in (19, 23):
        for x in (c - 2, c + 2):
            t.box(x, g + 1, z, x, g + 3, z, "deepslate_tiles")
        t.box(c - 2, g + 4, z, c + 2, g + 4, z, "deepslate_tiles")
        d.light(t, c, g + 3, z, True)
    t.set(c, g + 1, c, "anvil[facing=west]")
    for x, z in ((c - 1, c - 1), (c + 1, c + 1)):
        t.lantern(x, g + 1, z)
    return t


def void_entrance(d, seed):
    """A broken ring floats over the shaft, between islets and obelisks."""
    g = d.depth
    t = Template(25, g + 23, 25, seed)
    c = 12
    stairwell(d, t, 8, 8)
    ground_disc(t, g, c, c, 12, t.mix("end_stone", 6, "end_stone_bricks", 2, "obsidian", 1), (8, 8, 16, 16))
    ring = t.mix("obsidian", 5, "crying_obsidian", 2, "purpur_block", 2)
    for x in range(-9, 10):
        for y in range(-9, 10):
            r, a = math.hypot(x, y), math.atan2(y, x)
            if 6.9 < r < 8.5 and not 0.5 < a < 1.1:
                for z in (c, c + 1) if r > 7.4 else (c,):
                    t.set(c + x, g + 13 + y, z, ring())
    for x, y, z in ((18, 21, 11), (20, 19, 13), (17, 19, 14)):  # the missing piece
        t.set(x, g + y, z, "crying_obsidian")
    for cx, y, cz, r in ((3, 8, 6, 2.6), (21, 6, 5, 2.4), (4, 5, 19, 2.2), (20, 10, 19, 2.6)):  # islets
        for x in range(25):
            for z in range(25):
                far = math.hypot(x - cx, z - cz)
                if far < r:
                    t.box(x, g + y - round((r - far) * 1.3), z, x, g + y, z, "end_stone")
        t.box(cx, g + y + 1, cz, cx, g + y + 2, cz, "purpur_pillar[axis=y]")
        t.set(cx, g + y + 3, cz, "end_rod[facing=up]")
    for x, z, h in ((5, 12, 6), (19, 12, 7), (8, 4, 9), (16, 4, 5)):  # obelisks
        t.box(x - 1, g - 2, z - 1, x + 1, g + 1, z + 1, "end_stone_bricks")
        t.box(x, g + 2, z, x, g + h, z, "purpur_pillar[axis=y]")
        t.set(x, g + h + 1, z, "crying_obsidian")
    t.box(c - 1, g + 1, c - 1, c + 1, g + 1, c + 1, "end_stone_bricks")
    t.set(c, g + 2, c, "end_rod[facing=up]")
    door_way(t, g, c, 16, 23, "purpur_block")
    for z in (18, 22):
        for x in (c - 2, c + 2):
            t.box(x, g + 1, z, x, g + 2, z, "end_stone_brick_wall")
            t.set(x, g + 3, z, "end_rod[facing=up]")
    return t


def abyss_entrance(d, seed):
    """The bones of something huge; sculk grows between the ribs."""
    g = d.depth
    t = Template(25, g + 15, 27, seed)
    c, bone = 12, "bone_block[axis=y]"
    stairwell(d, t, 8, 9)
    ground_disc(t, g, c, 13, 12.5, t.mix("sculk", 5, "deepslate[axis=y]", 2, "prismarine", 2, "mud", 2), (8, 9, 16, 17))
    for n, z in enumerate(range(5, 24, 3)):  # ribs, some broken
        size = 9 - abs(n - 2) * 0.55
        for k in range(61):
            a = math.pi * k / 60
            x, y = round(c + size * math.cos(a)), round((size + 2) * math.sin(a))
            if not (n in (3, 5) and 0.9 < a < 1.25) and y >= 0 and (n < 6 or y < 5):
                t.box(x, g + y, z, x, g + y, z, bone)
                if y < 4:
                    t.set(x, g + y, z + 1, bone)
        if n < 6:
            t.box(c, g + round(size + 2), z, c, g + round(size + 2), z + 2, "bone_block[axis=z]")
            t.set(c, g + round(size + 2) + 1, z, bone)
    for x in range(c - 4, c + 5):  # skull
        for y in range(1, 9):
            for z in range(0, 5):
                if math.hypot((x - c) / 4.4, (y - 4) / 4.4, (z - 3) / 3.2) < 1:
                    t.set(x, g + y, z, bone)
    for x in (c - 2, c + 2):
        t.box(x, g + 5, 4, x, g + 6, 4, "sculk")
        t.set(x, g + 5, 5, "soul_wall_torch[facing=south]")
    for x, z, h in ((3, 9, 6), (21, 15, 8), (4, 20, 4), (20, 6, 5)):  # drowned columns
        t.box(x, g - 2, z, x, g + h, z, "prismarine_bricks")
        t.set(x, g + h + 1, z, "sea_lantern")
    door_way(t, g, c, 17, 25, t.mix("dark_prismarine", 3, "sculk", 1, "prismarine_bricks", 2))
    for x in (c - 2, c + 2):
        t.box(x, g + 1, 24, x, g + 2, 24, "prismarine_wall")
        d.light(t, x, g + 3, 24)
    d.light(t, c, g + 1, 13)
    return t


def room_vein(d, seed):
    """Mine: a worked-out vein with some ore left, props and a track."""
    t = Template(13, 7, 11, seed)
    ore = t.mix("stone", 9, "andesite", 3, "coal_ore", 2, "iron_ore", 1.5, "copper_ore", 1.5)
    t.shell(0, 0, 0, 12, 6, 10, ore, t.mix("stone", 3, "gravel", 1, "cobblestone", 2))
    for x in range(1, 12):  # uneven walls
        for z, p in ((1, 0.5), (9, 0.35)):
            if t.chance(p) and not 4 <= x <= 8:
                t.box(x, 1, z, x, t.rng.randint(1, 5), z, ore)
    for z in (2, 5, 8):
        for x in (2, 10):
            t.box(x, 1, z, x, 4, z, "spruce_log[axis=y]")
        t.box(1, 5, z, 11, 5, z, "stripped_spruce_log[axis=x]")
        t.set(3, 4, z, "spruce_stairs[facing=west,half=top]")
        t.set(9, 4, z, "spruce_stairs[facing=east,half=top]")
    for z in range(3, 10):
        t.set(6, 1, z, "rail[shape=north_south,waterlogged=false]")
    t.set(6, 1, 2, "coal_block")
    t.spawner(4, 1, 4, d.mob("zombie"), d.fighter)
    t.chest(8, 1, 1, "south", f"dungeon_{d.loot}")
    t.barrel(9, 1, 1)
    d.light(t, 6, 4, 5, True)
    d.light(t, 4, 4, 8, True)
    d.entry(t, 6, 10)
    d.webs(t, 0.05)
    return t


def room_store(d, seed):
    """Hideout: barrels full of stolen wine, a table with cards."""
    t = Template(13, 7, 11, seed)
    t.shell(0, 0, 0, 12, 6, 10, d.walls(t), t.mix("dark_oak_planks", 5, "packed_mud", 1))
    for x in range(1, 12):
        if x % 4 == 0:
            t.box(x, 1, 1, x, 5, 1, "oak_log[axis=y]")
        else:
            for y in (1, 2, 3):
                if y < 3 or t.chance(0.5):
                    t.barrel(x, y, 1, "south", f"dungeon_{d.loot}" if (x, y) == (6, 1) else None)
    t.box(4, 1, 5, 5, 1, 5, "dark_oak_slab[type=top]")
    t.set(4, 2, 5, "candle[candles=2,lit=true,waterlogged=false]")
    t.set(3, 1, 5, "dark_oak_stairs[facing=west]")
    t.set(6, 1, 5, "dark_oak_stairs[facing=east]")
    for x, z in ((1, 7), (1, 8), (11, 4)):
        t.set(x, 1, z, "hay_block[axis=x]")
    t.set(11, 2, 4, "target[power=0]")
    t.set(2, 1, 8, "red_carpet")
    t.box(1, 5, 5, 11, 5, 5, "oak_log[axis=x]")
    t.spawner(9, 1, 5, d.mob("zombie"), d.fighter)
    t.chest(11, 1, 7, "west", f"dungeon_{d.loot}")
    d.light(t, 4, 4, 5, True)
    d.light(t, 8, 4, 5, True)
    d.entry(t, 6, 10)
    d.webs(t, 0.04)
    return t


def room_eggs(d, seed):
    """Spider nest: cocoons hang from the ceiling, the brood sits in the middle."""
    t = Template(13, 8, 13, seed)
    rock = t.mix("mossy_cobblestone", 3, "rooted_dirt", 3, "dark_oak_wood[axis=y]", 2, "tuff", 1)
    t.shell(0, 0, 0, 12, 7, 12, rock, t.mix("rooted_dirt", 3, "coarse_dirt", 2, "moss_block", 2))
    for x in range(1, 12):
        for z in range(1, 12):
            r = math.hypot(x - 6, z - 6) + t.rng.uniform(-0.6, 0.6)
            if r > 6 and z < 10:
                t.box(x, 1, z, x, 6, z, rock)
            elif r > 4.8:
                t.set(x, 6, z, rock())
            elif t.chance(0.08) and not 5 <= x <= 7:
                t.set(x, t.rng.randint(1, 5), z, "cobweb")
    t.box(5, 1, 9, 7, 3, 11, "air")
    for x, z, y in ((3, 4, 3), (9, 5, 2), (8, 8, 4), (3, 8, 3), (6, 2, 3)):
        t.box(x, y + 2, z, x, 6, z, "cobweb")
        t.box(x, y, z, x, y + 1, z, "white_wool")
    for x, z in ((5, 5), (6, 5), (7, 6), (6, 6), (5, 6)):
        t.set(x, 1, z, "bone_block[axis=y]" if (x, z) == (6, 6) else "white_wool")
    t.spawner(6, 2, 5, "spider")
    t.spawner(9, 1, 8, "cave_spider")
    t.chest(6, 1, 3, "south", f"dungeon_{d.loot}")
    d.light(t, 4, 1, 9)
    d.entry(t, 6, 12)
    return t


def room_engine(d, seed):
    """Copper works: a machine of gears that nobody understands any more."""
    t = Template(13, 8, 13, seed)
    t.shell(0, 0, 0, 12, 7, 12, d.walls(t), t.mix(*d.floor))
    for cx, cy, size, mat in ((4, 4, 2.5, "waxed_copper_block"), (9, 3, 1.6, "waxed_weathered_copper")):  # gears on the wall
        for x in range(1, 12):
            for y in range(1, 7):
                r, a = math.hypot(x - cx, y - cy), math.atan2(y - cy, x - cx)
                if r < 0.5 or size - 1 < r <= size + 0.35 * (math.cos(a * 8) > 0):
                    t.set(x, y, 1, "waxed_chiseled_copper" if r < 0.5 else mat)
    t.box(5, 0, 5, 7, 0, 7, "waxed_copper_grate[waterlogged=false]")
    t.box(6, 1, 6, 6, 6, 6, "waxed_chiseled_copper")
    for dx, dz in DIRS.values():
        t.set(6 + dx, 1, 6 + dz, "waxed_cut_copper")
        t.set(6 + dx, 6, 6 + dz, "waxed_copper_bulb[lit=true,powered=false]")
    for x in (1, 11):
        t.box(x, 1, 4, x, 6, 4, "lightning_rod[facing=up,powered=false,waterlogged=false]")
        t.box(x, 1, 8, x, 6, 8, "lightning_rod[facing=up,powered=false,waterlogged=false]")
        t.set(x, 1, 6, "piston[extended=false,facing=up]")
    t.spawner(3, 1, 4, d.mob("zombie"), d.fighter)
    t.spawner(9, 1, 8, d.mob("skeleton"), d.archer)
    t.chest(11, 1, 2, "west", f"dungeon_{d.loot}")
    d.light(t, 3, 6, 9, True)
    d.entry(t, 6, 12)
    return t


def room_altar(d, seed):
    """Cult: benches in front of a bloody altar."""
    t = Template(13, 8, 13, seed)
    t.shell(0, 0, 0, 12, 7, 12, d.walls(t), t.mix(*d.floor))
    for k in range(16):
        a = k * math.pi / 8
        t.set(round(6 + 3 * math.cos(a)), 0, round(5 + 3 * math.sin(a)), "red_concrete")
    t.box(5, 1, 2, 7, 1, 2, "chiseled_nether_bricks")
    t.set(5, 2, 2, "red_candle[candles=4,lit=true,waterlogged=false]")
    t.set(7, 2, 2, "red_candle[candles=3,lit=true,waterlogged=false]")
    t.skull(6, 2, 2, "skeleton_skull[powered=false,rotation=0]")
    for x in (4, 8):
        t.box(x, 1, 1, x, 6, 1, "red_nether_brick_wall")
        t.set(x, 5, 2, "red_wall_banner[facing=south]", {"id": "minecraft:banner"})
    for z in (7, 9):
        for x in (2, 3, 4, 8, 9, 10):
            if t.chance(0.85):
                t.set(x, 1, z, "dark_oak_stairs[facing=south]")
    for x in (1, 11):
        for z in (1, 11):
            t.box(x, 1, z, x, 6, z, d.pillar)
    t.spawner(2, 1, 4, "vindicator", None, True)
    t.spawner(10, 1, 4, "witch", None, True)
    t.chest(10, 1, 1, "south", f"dungeon_{d.loot}")
    d.light(t, 6, 6, 5, True)
    d.entry(t, 6, 12)
    d.webs(t, 0.04)
    return t


def room_forge(d, seed):
    """Forge: streams of lava on both sides of the anvils."""
    t = Template(13, 8, 13, seed)
    t.shell(0, 0, 0, 12, 7, 12, d.walls(t), "deepslate_tiles")
    t.box(1, 1, 1, 11, 1, 11, t.mix(*d.floor))
    for x in (2, 10):
        t.box(x, 1, 2, x, 1, 10, "lava[level=0]")
        for z in (4, 8):
            t.set(x, 1, z, "polished_blackstone")
        for z in (2, 6, 10):
            t.box(1 if x == 2 else 11, 2, z, 1 if x == 2 else 11, 6, z, d.pillar)
    for z, block in ((3, "anvil[facing=west]"), (6, "smithing_table"), (8, "chipped_anvil[facing=west]")):
        t.set(4 if z == 6 else 8, 2, z, block)
    t.set(4, 2, 1, "blast_furnace[facing=south,lit=true]", {"id": "minecraft:blast_furnace"})
    t.set(8, 2, 1, "blast_furnace[facing=south,lit=true]", {"id": "minecraft:blast_furnace"})
    for x in (4, 8):
        t.box(x, 3, 1, x, 6, 1, "deepslate_tile_wall")
    t.spawner(4, 2, 4, "blaze", None, True)
    t.spawner(8, 2, 5, "wither_skeleton", None, True)
    t.chest(6, 2, 1, "south", f"dungeon_{d.loot}")
    d.light(t, 6, 6, 6, True)
    d.entry(t, 6, 12, 1)
    return t


def armored(d, t):
    """The piece with an outer shell of bedrock: mining fatigue only works inside, so anything else can be dug
    through from outside. So nobody digs around the monsters. Moves everything by one block and the passages to the new edge."""
    w, h, depth = t.size
    out = Template(w + 2, h + 2, depth + 2)
    out.box(0, 0, 0, w + 1, h + 1, depth + 1, "bedrock")
    assert not t.entities
    doors = []
    for (x, y, z), block in t.b.items():
        out.b[x + 1, y + 1, z + 1] = block
        if block[0] == "jigsaw":
            doors.append((x + 1, y + 1, z + 1, block))
    for x, y, z, block in doors:
        dx, dz = DIRS[block[1]["orientation"].split("_")[0]]
        wx, wz = abs(dz), abs(dx)
        out.set(x, y, z, "air")
        out.box(x + dx - wx, y, z + dz - wz, x + dx + wx, y + 2, z + dz + wz, "air")
        out.box(x + dx - wx, y - 1, z + dz - wz, x + dx + wx, y - 1, z + dz + wz, d.bricks)
        out.b[x + dx, y, z + dz] = block
    return out


# The hardcore fortresses: larger rooms with the same double shell. The floor is at y=1.

def bunker(d, w, h, depth, seed):
    t = Template(w, h, depth, seed)
    t.shell(0, 0, 0, w - 1, h - 1, depth - 1, "bedrock", "bedrock")
    t.shell(1, 1, 1, w - 2, h - 2, depth - 2, d.walls(t), t.mix(*d.floor))
    return t


def bunker_door(d, t, facing, x, z, pool=None):
    """Opening through both shells. Without pool: the way in."""
    dx, dz = DIRS[facing]
    if pool:
        d.exit(t, facing, x, z, pool, 1)
    else:
        d.entry(t, x, z, 1)
    ix, iz = x - dx, z - dz
    wx, wz = (1, 0) if dz else (0, 1)
    for i in (-2, 2):  # the door puts an ornament there: a soft spot in the shell
        t.set(x + i * wx, 3, z + i * wz, "bedrock")
    t.box(ix - wx, 2, iz - wz, ix + wx, 4, iz + wz, "air")
    t.box(min(x, ix) - wx, 1, min(z, iz) - wz, max(x, ix) + wx, 1, max(z, iz) + wz, d.bricks)


def fortress_hall(d, seed):
    t = bunker(d, 19, 11, 19, seed)
    for x in (4, 14):
        for z in (4, 14):
            t.box(x, 2, z, x, 9, z, d.pillar)
            t.set(x, 2, z, d.accent)
            for k, (dx, dz) in DIRS.items():
                t.set(x + dx, 9, z + dz, f"{d.brick}_stairs[facing={OPP[k]},half=top]")
                t.set(x + dx, 2, z + dz, f"{d.brick}_stairs[facing={OPP[k]}]")
    for x in range(6, 13):
        for z in range(6, 13):
            r = math.hypot(x - 9, z - 9)
            if r < 3.6:
                t.set(x, 1, z, d.glow if r > 2.9 else d.core)
    t.box(8, 2, 8, 10, 2, 10, d.bricks)
    t.set(9, 2, 9, d.fire[0])
    t.set(9, 3, 9, d.fire[1])
    for x, z in ((8, 8), (10, 8), (8, 10), (10, 10)):
        t.box(x, 3, z, x, 4, z, d.wall_block)
        t.skull(x, 5, z, "skeleton_skull[powered=false,rotation=0]")
    t.barrel(16, 2, 16, "up", "dungeon_supplies")  # food and arrows before the fight
    t.barrel(2, 2, 16, "up", "dungeon_supplies")
    t.spawner(2, 2, 2, d.mob("wither_skeleton"), None, True)
    t.spawner(16, 2, 2, d.mob("skeleton"), d.archer, True)
    for x, z in ((4, 9), (14, 9), (9, 4), (9, 14)):
        t.set(x, 9, z, "iron_chain[axis=y,waterlogged=false]")
        d.light(t, x, 8, z, True)
    bunker_door(d, t, "south", 9, 18)
    bunker_door(d, t, "west", 0, 9, f"way_{d.wings[0]}")
    bunker_door(d, t, "east", 18, 9, f"way_{d.wings[1]}")
    bunker_door(d, t, "north", 9, 0, "way_throne")
    d.webs(t, 0.04)
    return t


def fortress_way(d, seed, out):
    """Corridor with poisoned arrows from both sides."""
    t = bunker(d, 7, 7, 13, seed)
    poison = {"components": {"minecraft:potion_contents": {"potion": "minecraft:strong_poison"}}}
    for z in (3, 6, 9):
        for x, f in ((2, "west"), (4, "east")):
            t.set(x, 4, z, f"{d.brick}_stairs[facing={f},half=top]")
    for z, side in ((4, 1), (5, 5), (7, 1), (8, 5)):
        t.set(side, 2, z, f"dispenser[facing={'east' if side == 1 else 'west'},triggered=false]", {
            "id": "minecraft:dispenser", "Items": [
                {"Slot": Byte(i), "id": "minecraft:tipped_arrow", "count": 8, **poison} for i in range(3)]})
        t.set(2 if side == 1 else 4, 2, z, "polished_blackstone_pressure_plate[powered=false]")
    t.skull(3, 2, 6, "skeleton_skull[powered=false,rotation=3]")
    bunker_door(d, t, "south", 3, 12)
    bunker_door(d, t, "north", 3, 0, out)
    return t


ARENAS = {
    "bone": dict(soul=True, floor=("bone_block[axis=y]", 1, "soul_soil", 3, "soul_sand", 1, "deepslate_tiles", 3),
                 post="bone_block[axis=y]", low="bone_block[axis=x]"),
    "ember": dict(soul=False, floor=("magma_block", 1, "nether_bricks", 3, "red_nether_bricks", 2, "blackstone", 2),
                  post="polished_blackstone_bricks", foot="nether_brick_wall", band="magma_block", low="nether_bricks"),
    "star": dict(soul=False, floor=("end_stone", 3, "purpur_block", 2, "end_stone_bricks", 3, "obsidian", 1),
                 post="purpur_pillar[axis=y]", foot="end_stone_brick_wall", band="purple_stained_glass", low="purpur_block"),
    "shade": dict(soul=True, floor=("obsidian", 4, "crying_obsidian", 1, "blackstone", 3),
                  post="obsidian", foot="polished_blackstone_wall", band="crying_obsidian", low="obsidian"),
    "tide": dict(soul=False, floor=("prismarine", 4, "dark_prismarine", 2, "prismarine_bricks", 2),
                 post="prismarine_bricks", foot="prismarine_wall", band="sea_lantern", low="dark_prismarine"),
    "echo": dict(soul=True, floor=("sculk", 5, "deepslate_tiles", 2, "bone_block[axis=y]", 1),
                 post="bone_block[axis=y]", low="sculk"),
}


def arena(d, seed, kind):
    """A wing: clearing its trial spawner is the only way to its key."""
    t = bunker(d, 21, 12, 21, seed)
    look = ARENAS[kind]
    floor = t.mix(*look["floor"])
    for x in range(2, 19):
        for z in range(2, 19):
            if math.hypot(x - 10, z - 10) + t.rng.uniform(-0.6, 0.6) < 7.5:
                t.set(x, 1, z, floor())
    for x, z in ((5, 5), (15, 5), (5, 15), (15, 15)):  # cover
        if "foot" not in look:  # ribs
            t.box(x, 2, z, x, 7, z, look["post"])
            s = 1 if x < 10 else -1
            t.box(min(x, x + 2 * s), 8, z, max(x, x + 2 * s), 8, z, "bone_block[axis=x]")
        else:
            t.box(x, 2, z, x, 10, z, look["post"])
            for dx, dz in DIRS.values():
                t.set(x + dx, 2, z + dz, look["foot"])
            t.box(x, 4, z, x, 5, z, look["band"])
    for x, z in ((10, 4), (4, 10), (16, 10)):
        t.box(x - 1, 2, z, x + 1, 2, z, look["low"])
    t.box(9, 1, 9, 11, 1, 11, d.accent)
    t.trial_spawner(10, 2, 10, f"dungeon_{d.id}_{kind}")
    for x, z in ((7, 7), (13, 7), (7, 13), (13, 13)):
        t.set(x, 10, z, "iron_chain[axis=y,waterlogged=false]")
        t.lantern(x, 9, z, True, look["soul"])
    bunker_door(d, t, "south", 10, 20)
    d.webs(t, 0.05)
    return t


def throne(d, seed):
    """The last fight and the three vaults, one for each key."""
    t = bunker(d, 25, 14, 23, seed)
    for x in (5, 19):
        for z in (7, 12, 17):
            t.box(x, 2, z, x, 12, z, d.pillar)
            t.set(x, 2, z, d.accent)
            t.set(x, 12, z, d.accent)
            for dx, f in ((-1, "east"), (1, "west")):
                t.set(x + dx, 12, z, f"{d.brick}_stairs[facing={f},half=top]")
                t.set(x + dx, 2, z, f"{d.brick}_stairs[facing={f}]")
    for z in range(6, 21):
        t.box(10, 1, z, 14, 1, z, t.mix(d.core, 3, d.glow, 1, d.bricks, 3))
    t.box(4, 2, 2, 20, 2, 4, d.bricks)
    t.box(4, 2, 5, 20, 2, 5, f"{d.brick}_stairs[facing=north]")
    for x, key in ((7, d.wings[0]), (12, "throne"), (17, d.wings[1])):
        t.box(x - 1, 3, 2, x + 1, 5, 2, d.back)
        t.set(x, 4, 2, d.glow)
        t.set(x, 2, 3, d.accent)
        t.vault(x, 3, 3, f"{d.id}_{key}", f"dungeon_vault_{d.id}_{key}")
        for dx in (-1, 1):
            t.skull(x + dx, 6, 2, "skeleton_skull[powered=false,rotation=8]")
    t.box(10, 6, 2, 14, 8, 2, d.back)  # the middle one is a throne
    t.box(12, 9, 2, 12, 10, 2, d.glow)
    for x in (10, 14):
        t.box(x, 9, 2, x, 10, 2, d.wall_block)
    t.box(11, 1, 11, 13, 1, 13, d.accent)
    t.trial_spawner(12, 2, 12, f"dungeon_{d.id}_throne")
    for x in (9, 15):
        for z in (8, 16):
            t.box(x, 11, z, x, 12, z, "iron_chain[axis=y,waterlogged=false]")
            d.light(t, x, 10, z, True)
    for x, z in ((2, 2), (22, 2), (2, 20), (22, 20)):
        t.set(x, 1, z, d.fire[0])
        t.set(x, 2, z, d.fire[1])
    bunker_door(d, t, "south", 12, 22)
    d.webs(t, 0.04)
    return t


KINDS = {d.id: d for d in (
    Dungeon("easy", bricks="stone_bricks", brick="stone_brick", rough="cobblestone", accent="chiseled_stone_bricks",
            pillar="stripped_spruce_log[axis=y]", wood="spruce",
            floor=("stone_bricks", 4, "cobblestone", 2, "andesite", 2, "gravel", 0.5, "mossy_cobblestone", 1)),
    Dungeon("hard", tier=3, soul=True, bricks="deepslate_bricks", brick="deepslate_brick", rough="cobbled_deepslate",
            third="tuff", rock="deepslate[axis=y]", accent="chiseled_deepslate", pillar="polished_basalt[axis=y]", wood="dark_oak",
            carpet="purple", rim=("polished_blackstone_brick", "polished_blackstone_bricks"),
            floor=("deepslate_tiles", 5, "cracked_deepslate_tiles", 2, "blackstone", 2, "gilded_blackstone", 0.15)),
    Dungeon("tomb", tier=2, bricks="cut_sandstone", brick="smooth_sandstone", rough="sandstone", third="smooth_sandstone",
            rock="sandstone", accent="chiseled_sandstone", pillar="chiseled_sandstone", wood="acacia", carpet="orange",
            rim=("smooth_sandstone", "orange_terracotta"), wall_block="sandstone_wall",
            mobs={"zombie": "husk", "skeleton": "parched"}, own_room=room_pots,
            floor=("smooth_sandstone", 5, "cut_sandstone", 3, "orange_terracotta", 1)),
    Dungeon("bog", tier=2, bricks="mud_bricks", brick="mud_brick", rough="packed_mud", third="mossy_cobblestone", rock="packed_mud",
            accent="chiseled_stone_bricks", pillar="mangrove_log[axis=y]", wood="mangrove", carpet="green",
            rim=("mud_brick", "moss_block"), mobs={"skeleton": "bogged"}, own_room=room_pool,
            floor=("mud_bricks", 4, "packed_mud", 3, "moss_block", 2, "mossy_cobblestone", 1)),
    Dungeon("frost", tier=3, soul=True, bricks="tuff_bricks", brick="tuff_brick", rough="packed_ice", third="snow_block",
            rock="packed_ice", accent="chiseled_tuff_bricks", pillar="packed_ice", wood="spruce", carpet="light_blue",
            rim=("tuff_brick", "blue_ice"), mobs={"skeleton": "stray", "wither_skeleton": "stray"}, own_room=room_ice,
            floor=("tuff_bricks", 4, "polished_tuff", 2, "packed_ice", 2, "snow_block", 1)),
    Dungeon("nightmare", tier=4, soul=True, depth=6 * TURN, bricks="polished_blackstone_bricks", brick="polished_blackstone_brick",
            wings=("bone", "ember"), wall_block="polished_blackstone_wall", rough="blackstone", third="obsidian", rock="blackstone", accent="chiseled_polished_blackstone",
            pillar="polished_basalt[axis=y]", wood="dark_oak",
            floor=("polished_blackstone_bricks", 4, "cracked_polished_blackstone_bricks", 2, "deepslate_tiles", 3, "sculk", 1)),
    Dungeon("mine", bricks="cobblestone", brick="cobblestone", rough="stone", accent="stripped_spruce_wood[axis=y]",
            pillar="spruce_log[axis=y]", wood="spruce", carpet="brown", rim=("cobblestone", "spruce_planks"), own_room=room_vein,
            floor=("stone", 3, "cobblestone", 3, "gravel", 1, "andesite", 1)),
    Dungeon("cellar", bricks="bricks", brick="brick", rough="cobblestone", third="granite", accent="polished_granite",
            pillar="oak_log[axis=y]", wood="dark_oak", rim=("brick", "dark_oak_planks"), own_room=room_store,
            floor=("dark_oak_planks", 4, "bricks", 2, "packed_mud", 1)),
    Dungeon("nest", tier=2, bricks="mossy_cobblestone", brick="mossy_cobblestone", rough="rooted_dirt", third="dark_oak_wood[axis=y]",
            accent="stripped_dark_oak_wood[axis=y]", pillar="dark_oak_log[axis=y]", wood="dark_oak", carpet="white",
            rim=("mossy_cobblestone", "moss_block"), mobs={"zombie": "cave_spider", "skeleton": "spider"}, own_room=room_eggs,
            floor=("mossy_cobblestone", 3, "rooted_dirt", 2, "coarse_dirt", 2, "moss_block", 1)),
    Dungeon("copper", tier=2, bricks="waxed_cut_copper", brick="waxed_cut_copper", rough="waxed_exposed_cut_copper",
            third="tuff_bricks", accent="waxed_chiseled_copper", pillar="waxed_weathered_copper", wood="dark_oak", carpet="orange",
            rim=("waxed_oxidized_cut_copper", "waxed_oxidized_copper"), wall_block="tuff_brick_wall", own_room=room_engine,
            floor=("tuff_bricks", 4, "polished_tuff", 3, "waxed_cut_copper", 1)),
    Dungeon("cult", tier=3, bricks="red_nether_bricks", brick="red_nether_brick", rough="nether_bricks", third="polished_blackstone",
            rock="blackstone", accent="chiseled_nether_bricks", pillar="stripped_crimson_stem[axis=y]", wood="dark_oak",
            rim=("nether_brick", "chiseled_nether_bricks"), own_room=room_altar,
            mobs={"zombie": "vindicator", "skeleton": "pillager", "wither_skeleton": "vindicator"},
            floor=("polished_blackstone_bricks", 4, "nether_bricks", 2, "blackstone", 2)),
    Dungeon("forge", tier=3, bricks="deepslate_tiles", brick="deepslate_tile", rough="smooth_basalt", third="magma_block",
            rock="basalt[axis=y]", accent="chiseled_deepslate", pillar="polished_basalt[axis=y]", wood="dark_oak", carpet="orange",
            rim=("deepslate_tile", "polished_basalt[axis=y]"), own_room=room_forge,
            mobs={"zombie": "wither_skeleton", "skeleton": "blaze", "witch": "blaze", "cave_spider": "magma_cube"},
            floor=("polished_blackstone", 3, "deepslate_tiles", 4, "smooth_basalt", 2)),
    Dungeon("void", tier=4, depth=6 * TURN, wings=("star", "shade"), bricks="end_stone_bricks", brick="end_stone_brick",
            rough="end_stone", third="purpur_block", accent="purpur_pillar[axis=y]", pillar="purpur_pillar[axis=y]", wood="dark_oak",
            core="obsidian", fire=("end_stone", "end_rod[facing=up]"),
            floor=("end_stone_bricks", 4, "purpur_block", 2, "end_stone", 2, "obsidian", 0.5)),
    Dungeon("abyss", tier=4, soul=True, depth=6 * TURN, wings=("tide", "echo"), bricks="prismarine_bricks", brick="prismarine_brick",
            rough="prismarine", third="dark_prismarine", accent="dark_prismarine", pillar="dark_prismarine", wood="dark_oak",
            wall_block="prismarine_wall", glow="sea_lantern", back="deepslate_tiles",
            mobs={"skeleton": "bogged", "wither_skeleton": "drowned"},
            floor=("dark_prismarine", 3, "prismarine_bricks", 3, "sculk", 2, "deepslate_tiles", 1)),
)}
# Everything that depends on the difficulty in one place. armor: what the curse asks for (see "ready" in build)
TIERS = {1: "easy", 2: "normal", 3: "hard", 4: "hardcore"}
ARMOR = {2: (("iron", "diamond", "netherite"), False, "mindestens 3 Teile Eisenrüstung"),
         3: (("diamond", "netherite"), False, "mindestens 3 Teile Diamantrüstung"),
         4: (("netherite",), True, "mindestens 3 Teile verzauberte Netheritrüstung")}
ENTRANCES = {"easy": easy_entrance, "hard": hard_entrance, "tomb": tomb_entrance, "bog": bog_entrance, "frost": frost_entrance,
             "nightmare": nightmare_entrance, "mine": mine_entrance, "cellar": cellar_entrance, "nest": nest_entrance,
             "copper": copper_entrance, "cult": cult_entrance, "forge": forge_entrance, "void": void_entrance, "abyss": abyss_entrance}


TOP = 14  # blocks of the entrance below the ground that belong to its upper part


def split(t, y):
    """The part below y and the rest. The rest keeps its place in the full size: both must start at the same height,
    where the game checks the biome (deep down it can be a cave biome), or there are buildings without a dungeon."""
    low, high = Template(t.size[0], y, t.size[2]), Template(*t.size)
    assert not t.entities
    for (x, h, z), block in t.b.items():
        (low if h < y else high).b[x, h, z] = block
    return low, high


def dungeon_parts(d):
    """"top" is a structure of its own: the rooms get rock around them, so that they do not hang in caves
    (terrain_adaptation), and that would bury the building."""
    low, high = split(ENTRANCES[d.id](d, 5), d.depth - TOP)
    entrance, top = [low], [high]
    closed = [armored(d, cap(d, 40))]
    if d.wings:
        one, two = d.wings
        return {
            "entrance": entrance, "top": top, "hall": [fortress_hall(d, 6)],
            **{f"way_{k}": [fortress_way(d, 10 + i, k)] for i, k in enumerate((one, two, "throne"))},
            one: [arena(d, 20, one)], two: [arena(d, 21, two)], "throne": [throne(d, 30)], "cap": closed}
    parts = {
        "hall": [hall(d, 6)],
        "corridor": [corridor(d, 10, "plain", "room"), corridor(d, 11, "arrows", "room"), corridor(d, 12, "rubble", "room")],
        "way_to_treasure": [corridor(d, 13, "arrows", "treasure"), corridor(d, 14, "pit", "treasure")],
        "corridor_end": [corridor(d, 15, "plain", "room_end"), corridor(d, 16, "rubble", "room_end")],
        "room": [*([d.own_room(d, 27), d.own_room(d, 28)] if d.own_room else []),
                 room_crypt(d, 20), room_library(d, 21), room_den(d, 22), room_prison(d, 23)],
        "room_end": [*([d.own_room(d, 29)] if d.own_room else []), room_crypt(d, 24), room_library(d, 25), room_den(d, 26)],
        "treasure": [treasure(d, 30)],
    }
    return {"entrance": entrance, "top": top, **{k: [armored(d, t) for t in ts] for k, ts in parts.items()}, "cap": closed}


# ---------------------------------------------------------------- village parts

VILLAGE = {  # biome: palette, processors of its houses, colour, wood
    "plains": ("oak", "minecraft:mossify_10_percent", "red", "oak"),
    "taiga": ("spruce", "minecraft:mossify_10_percent", "blue", "spruce"),
    "savanna": ("acacia", "minecraft:empty", "orange", "acacia"),
    "snowy": ("snow", "minecraft:empty", "light_blue", "spruce"),
    "desert": ("sand", "minecraft:empty", "cyan", "jungle"),
}


def bed(t, color, x, y, z):
    """Foot at (x, z), head to the north."""
    t.set(x, y, z, f"{color}_bed[facing=north,occupied=false,part=foot]", {"id": "minecraft:bed"})
    t.set(x, y, z - 1, f"{color}_bed[facing=north,occupied=false,part=head]", {"id": "minecraft:bed"})


def village_jigsaws(t, biome, x, zombie=False, villagers=()):
    """Connector to the street in the south; villagers spawn on the given floor blocks."""
    t.jigsaw(x, 1, t.size[2] - 1, "south", "minecraft:building_entrance", "minecraft:building_entrance", "minecraft:empty")
    for x, y, z in villagers:
        t.jigsaw(x, y, z, "up", "minecraft:bottom", "minecraft:bottom",
                 f"minecraft:village/{biome}/{'zombie/' if zombie else ''}villagers", f"minecraft:{t.get(x, y, z)}")


def cottage(biome, zombie, seed):
    """Two beds. Half-timbered with porch and chimney; in the desert a flat roof with an upper room and an awning."""
    pal, _, color, wood = VILLAGE[biome]
    p = PALS[pal]
    desert = biome == "desert"
    ground = "sand" if desert else "grass_block[snowy=false]"
    t = Template(11, 11, 11, seed)
    x0, x1, z0, z1 = 1, 9, 1, 7
    t.box(0, 0, 0, 10, 0, 10, ground)
    t.box(x0, 0, z0, x1, 0, z1, t.mix(p.stone, 3, p.bricks, 1))
    t.box(x0, 1, z0, x1, 4, z1, p.plaster)
    t.box(x0, 1, z0, x1, 1, z1, p.stone)
    t.box(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, f"{wood}_planks")
    t.box(x0 + 1, 1, z0 + 1, x1 - 1, 4, z1 - 1, "air")
    if not desert:
        for z in (z0, z1):
            for x in (x0, 3, 7, x1):
                t.box(x, 1, z, x, 4, z, f"{wood}_log[axis=y]")
            t.box(x0, 4, z, x1, 4, z, f"{wood}_log[axis=x]")
        for x in (x0, x1):
            t.box(x, 4, z0 + 1, x, 4, z1 - 1, f"{wood}_log[axis=z]")
            t.box(x, 1, 4, x, 3, 4, f"{wood}_log[axis=y]")
    for x, z in ((2, z1), (8, z1), (2, z0), (8, z0), (x0, 3), (x1, 3)):
        if not desert or (x, z) != (2, z0):  # the ladder to the roof hangs there
            t.box(x, 2, z, x, 2 if desert else 3, z, "glass_pane")
    # Flower boxes under the front windows
    for x in (2, 8):
        t.set(x, 1, z1 + 1, ground)
        t.set(x, 2, z1 + 1, {"plains": "poppy", "savanna": "dandelion", "desert": "dead_bush"}.get(biome, "fern"))
        t.trapdoor(x - 1, 1, z1 + 1, wood, "west")
        t.trapdoor(x + 1, 1, z1 + 1, wood, "east")
        t.trapdoor(x, 1, z1 + 2, wood, "south")
    for half, y in (("lower", 1), ("upper", 2)):
        t.set(5, y, z1, f"{wood}_door[facing=north,half={half},hinge=left,open=false,powered=false]")
    if desert:
        t.box(x0, 5, z0, x1, 5, z1, "smooth_sandstone")
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    t.set(x, 6, z, "sandstone_wall" if (x + z) % 2 else "cut_sandstone")
        t.box(6, 6, 2, 8, 8, 4, "smooth_sandstone")
        t.box(7, 6, 3, 7, 7, 4, "air")
        t.box(5, 9, 1, 9, 9, 5, "smooth_sandstone_slab")
        for x in (2, 4, 6, 8):  # beam ends
            t.set(x, 4, z1 + 1, "stripped_jungle_log[axis=z]")
        for x in range(3, 8):
            t.box(x, 3, 8, x, 3, 9, f"{color if x % 2 else 'white'}_wool")
            t.set(x, 4, z1, "blue_terracotta" if x == 5 else "orange_terracotta" if x % 2 else p.plaster)
        for x in (3, 7):
            t.box(x, 1, 9, x, 2, 9, "jungle_fence")
        t.box(2, 1, 2, 2, 5, 2, "ladder[facing=south,waterlogged=false]")
        t.set(3, 6, 5, f"{color}_carpet")
        t.set(4, 6, 5, "white_carpet")
        t.set(5, 1, 3, "barrel[facing=up,open=false]", {"id": "minecraft:barrel"})
        t.chest(8, 1, 6, "west", "minecraft:chests/village/village_desert_house")
        bed(t, color, 6, 1, 3)
        bed(t, color, 8, 1, 3)
    else:
        for i in range(5):  # gable roof, ridge along x
            y = 4 + i
            for z in range(1 + i, 8 - i):
                for x in range(x0, x1 + 1):
                    if y > 4:
                        t.set(x, y, z, p.plaster if x in (x0, x1) else "air")
            for x in range(11):
                if i < 4:
                    t.set(x, y, i, f"{p.roof}_stairs[facing=south]")
                    t.set(x, y, 8 - i, f"{p.roof}_stairs[facing=north]")
                else:
                    t.set(x, y, 4, f"{p.roof}_slab")
                    t.set(x, y - 1, 4, f"{p.roof}_planks")
        for x in (0, 10):  # bargeboards
            for i in (1, 2, 3):
                t.set(x, 3 + i, i, f"{p.roof}_stairs[facing=north,half=top]")
                t.set(x, 3 + i, 8 - i, f"{p.roof}_stairs[facing=south,half=top]")
        for x in (x0, x1):
            t.set(x, 6, 4, "glass_pane")
        for x in (4, 6):  # porch
            t.box(x, 1, 9, x, 2, 9, f"{wood}_fence")
        for x in range(3, 8):
            t.box(x, 3, 8, x, 3, 9, f"{p.roof}_slab[type={'bottom' if x in (3, 7) else 'top'}]")
        # Chimney with a smoking fire
        t.box(x1, 0, 5, x1, 8, 5, t.mix("bricks", 3, p.stone, 1) if biome == "plains" else p.stone)
        t.box(x1 + 1, 1, 5, x1 + 1, 2, 5, p.stone)
        t.set(x1 + 1, 3, 5, f"{p.stone}_stairs[facing=west]")
        t.set(x1, 9, 5, "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
        t.set(x1 - 1, 1, 5, "furnace[facing=west,lit=false]", {"id": "minecraft:furnace"})
        t.set(3, 1, 2, "barrel[facing=up,open=false]", {"id": "minecraft:barrel"})
        t.set(6, 1, 3, f"{wood}_fence")
        t.set(6, 2, 3, f"{wood}_pressure_plate[powered=false]")
        t.set(7, 1, 3, f"{wood}_stairs[facing=east]")
        t.set(8, 1, 2, {"plains": "potted_poppy", "savanna": "potted_acacia_sapling"}.get(biome, "potted_fern"))
        t.chest(8, 1, 4, "west", f"minecraft:chests/village/village_{biome}_house")
        bed(t, color, 2, 1, 3)
        bed(t, color, 4, 1, 3)
    t.set(6, 3, 6, "wall_torch[facing=north]")
    for z in (8, 9, 10):  # path to the street
        t.set(5, 0, z, "smooth_sandstone" if desert else "dirt_path")
        t.box(5, 1, z, 5, 2, z, "air")
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, 5, zombie, ((5, 0, 5), (3, 0, 5)))
    return t


def snow(t):
    for (x, y, z), (name, _, _) in list(t.b.items()):
        if name == "grass_block" and t.get(x, y + 1, z) is None and t.chance(0.7):
            t.set(x, y + 1, z, "snow[layers=1]")


def stall(biome, seed):
    """Market stall with a striped awning."""
    pal, _, color, wood = VILLAGE[biome]
    p = PALS[pal]
    t = Template(7, 6, 7, seed)
    t.box(0, 0, 0, 6, 0, 6, "sand" if biome == "desert" else "grass_block[snowy=false]")
    t.box(1, 0, 1, 5, 0, 6, t.mix(p.stone, 2, "smooth_sandstone" if biome == "desert" else "gravel", 2, p.bricks, 1))
    t.box(1, 1, 1, 5, 4, 5, "air")
    for x in (1, 5):
        t.box(x, 1, 1, x, 3, 1, f"{wood}_fence")
        t.box(x, 1, 4, x, 2, 4, f"{wood}_fence")
    for x in range(1, 6):
        c = color if x % 2 else "white"
        t.box(x, 4, 1, x, 4, 2, f"{c}_wool")
        t.box(x, 3, 3, x, 3, 4, f"{c}_wool")
        t.set(x, 4, 3, f"{c}_carpet")
    t.box(2, 1, 4, 4, 1, 4, f"{wood}_slab[type=top]")
    t.set(2, 2, 4, "melon" if biome in ("desert", "savanna") else "pumpkin")
    t.set(3, 2, 4, "candle[candles=2,lit=true,waterlogged=false]")
    t.set(4, 2, 4, {"plains": "potted_dandelion", "taiga": "potted_red_mushroom", "snowy": "potted_fern",
                    "savanna": "potted_acacia_sapling", "desert": "potted_cactus"}[biome])
    t.barrel(2, 1, 1)
    t.set(3, 1, 1, "hay_block[axis=x]")
    t.barrel(4, 1, 1, "south")
    t.pot(4, 2, 1)
    t.lantern(3, 3, 2, True)
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, 3)
    return t


def garden(biome, seed):
    """Walled garden with a pond, a bench under a pergola and flowers."""
    pal, _, _, wood = VILLAGE[biome]
    p = PALS[pal]
    t = Template(9, 6, 9, seed)
    ground = "sand" if biome == "desert" else "grass_block[snowy=false]"
    t.box(0, 0, 0, 8, 0, 8, ground)
    for i in range(9):
        for x, z in ((i, 0), (0, i), (8, i), (i, 8)):
            if z != 8 or x not in (3, 4, 5):
                t.set(x, 0, z, p.stone)
                t.set(x, 1, z, f"{p.stone}_wall")
    for x, z in ((0, 0), (8, 0), (0, 8), (8, 8)):
        t.set(x, 1, z, p.bricks)
        t.lantern(x, 2, z)
    path = "smooth_sandstone" if biome == "desert" else "dirt_path"
    t.box(4, 0, 2, 4, 0, 8, path)
    t.box(2, 0, 4, 6, 0, 4, path)
    t.box(1, 0, 5, 3, 0, 7, p.stone)
    t.box(1, 1, 5, 3, 1, 7, f"{p.stone}_slab")
    t.set(2, 0, 6, "water[level=0]")
    t.set(2, 1, 6, "air")
    for x, z in ((5, 1), (7, 1), (5, 3), (7, 3)):
        t.set(x, 0, z, p.stone)
        t.box(x, 1, z, x, 2, z, f"{wood}_fence")
    t.set(6, 1, 1, f"{wood}_stairs[facing=north]")
    leaves = {"plains": "flowering_azalea_leaves", "savanna": "acacia_leaves", "desert": "jungle_leaves"}.get(biome, "spruce_leaves")
    for z in (1, 3):
        t.box(5, 3, z, 7, 3, z, f"stripped_{wood}_log[axis=x]")
        t.set(4, 3, z, f"{wood}_slab[type=top]")
        t.set(8, 3, z, f"{wood}_slab[type=top]")
    for x in (5, 6, 7):
        t.set(x, 3, 2, leaves)
        if t.chance(0.6):
            t.set(x, 4, t.rng.choice((1, 2, 3)), leaves)
    t.set(7, 1, 6, "composter[level=3]")
    flowers = {"plains": ["poppy", "cornflower", "oxeye_daisy", "azure_bluet", "dandelion"], "savanna": ["dandelion", "short_grass"],
               "taiga": ["fern", "short_grass", "dandelion"], "snowy": ["fern"], "desert": ["dead_bush"]}[biome]
    for x in range(1, 8):
        for z in range(1, 8):
            if t.get(x, 0, z) in ("grass_block", "sand") and t.free(x, 1, z) and t.chance(0.5):
                t.set(x, 1, z, t.rng.choice(flowers))
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, 4)
    return t


def village_look(biome):
    """Palette, colour, wood, material of roofs, ground and path of a village."""
    pal, _, color, wood = VILLAGE[biome]
    p, desert = PALS[pal], biome == "desert"
    return (p, color, wood, "smooth_sandstone" if desert else p.roof, "sand" if desert else "grass_block[snowy=false]",
            "smooth_sandstone" if desert else "dirt_path")


def full_block(roof):
    return roof if roof == "smooth_sandstone" else f"{roof}_planks"


def windmill(biome, zombie, seed):
    """Eight-sided tower with sails towards the street, a miller's room and the millstone upstairs."""
    p, color, wood, roof, ground, path = village_look(biome)
    t = Template(13, 16, 11, seed)
    cx, cz = 6, 5
    planks, stone = f"{wood}_planks", t.mix(p.stone, 3, p.bricks, 1)

    def disc(y, r, cut, mat):
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                if abs(x - cx) + abs(z - cz) <= cut:
                    t.set(x, y, z, mat() if callable(mat) else mat)

    disc(0, 5, 7, ground)
    disc(0, 3, 4, stone)
    disc(0, 2, 3, planks)
    for y in range(1, 11):
        disc(y, 3, 4, stone if y <= 3 else planks if y in (5, 10) else p.plaster)
        if y != 5:
            disc(y, 2, 3, "air")
    disc(10, 4, 5, f"{roof}_slab[type=top]")
    disc(10, 2, 3, "air")
    for i, (rad, cut) in enumerate(((3, 4), (2, 3), (1, 2), (0, 0))):
        disc(11 + i, rad, cut, full_block(roof))
    disc(11, 2, 3, "air")
    # Sails: axle through the front wall, a cloth on the same side of each arm
    t.box(cx, 9, 4, cx, 9, 9, f"stripped_{wood}_log[axis=z]")
    t.box(0, 9, 10, 12, 9, 10, f"stripped_{wood}_log[axis=x]")
    t.box(cx, 3, 10, cx, 15, 10, f"stripped_{wood}_log[axis=y]")
    t.set(cx, 9, 10, f"{wood}_wood[axis=z]")
    for i in range(2, 7):
        cloth = f"{color}_wool" if i == 6 else "white_wool"
        for x, y in ((cx + 1, 9 + i), (cx + i, 8), (cx - 1, 9 - i), (cx - i, 10)):
            t.set(x, y, 10, cloth)
    for half, y in (("lower", 1), ("upper", 2)):
        t.set(cx, y, cz + 3, f"{wood}_door[facing=north,half={half},hinge=left,open=false,powered=false]")
    for z in (9, 10):
        t.set(cx, 0, z, path)
        t.box(cx, 1, z, cx, 2, z, "air")
    for x in (cx - 3, cx + 3):
        t.set(x, 2, cz, "glass_pane")
        t.set(x, 7, cz, "glass_pane")
    # Miller's room
    t.box(8, 1, cz, 8, 5, cz, "ladder[facing=west,waterlogged=false]")
    bed(t, color, 5, 1, 5)
    t.set(6, 1, 3, "composter[level=4]")
    t.set(7, 1, 3, "hay_block[axis=y]")
    t.lantern(6, 4, 5, True)
    # Mill
    t.set(6, 6, 4, p.stone)
    t.set(6, 7, 4, "smooth_stone_slab")
    t.set(6, 8, 4, f"{wood}_fence")
    t.barrel(4, 6, 5, "east", "village_mill")
    t.set(5, 6, 3, "hay_block[axis=x]")
    t.lantern(7, 6, 3)
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, cx, zombie, ((6, 0, 6),))
    return t


def bell_tower(biome, seed):
    """Slim tower with an open belfry; whoever climbs it finds a barrel and the view."""
    p, color, wood, roof, ground, path = village_look(biome)
    t = Template(7, 20, 7, seed)
    wall = t.mix(p.stone, 2, p.bricks, 3)
    t.box(0, 0, 0, 6, 0, 6, ground)
    t.box(1, 0, 1, 5, 10, 5, wall)
    t.box(2, 1, 2, 4, 10, 4, "air")
    for x in (1, 5):
        for z in (1, 5):
            t.box(x, 1, z, x, 15, z, f"{wood}_log[axis=y]")
    t.box(2, 11, 2, 4, 11, 4, f"{wood}_planks")
    for i in range(2, 5):
        for x, z, axis in ((i, 1, "x"), (i, 5, "x"), (1, i, "z"), (5, i, "z")):
            t.set(x, 11, z, f"{wood}_log[axis={axis}]")
            t.set(x, 12, z, f"{wood}_fence")
            t.set(x, 5, z, p.band)
    for y in (4, 8):  # slits
        for x, z in ((3, 5), (1, 3), (5, 3)):
            t.set(x, y, z, "iron_bars")
    t.box(2, 12, 2, 4, 14, 4, "air")
    for i in range(4):  # spire
        y = 15 + i
        t.box(i, y, i, 6 - i, y, 6 - i, full_block(roof))
        for k in range(i, 7 - i) if i < 3 else ():
            for x, z, f in ((k, i, "south"), (k, 6 - i, "north"), (i, k, "east"), (6 - i, k, "west")):
                if (x, z) not in ((i, k), (6 - i, k)) or i < k < 6 - i:
                    t.set(x, y, z, f"{roof}_stairs[facing={f}]")
    t.set(3, 19, 3, "lightning_rod[facing=up,powered=false,waterlogged=false]")
    t.set(3, 14, 3, "bell[attachment=ceiling,facing=north,powered=false]", {"id": "minecraft:bell"})
    t.box(3, 1, 2, 3, 11, 2, "ladder[facing=south,waterlogged=false]")
    t.box(3, 1, 5, 3, 2, 5, "air")
    t.set(3, 0, 6, path)
    t.barrel(4, 12, 2, "up", "village_tower")
    t.lantern(2, 12, 4)
    t.lantern(4, 1, 4)
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, 3)
    return t


def tavern(biome, zombie, seed):
    """Two floors, the upper one juts out over the street: bar, tables, guest beds."""
    p, color, wood, roof, ground, path = village_look(biome)
    desert = biome == "desert"
    t = Template(13, 15, 12, seed)
    planks, log = f"{wood}_planks", f"{wood}_log"
    t.box(0, 0, 0, 12, 0, 11, ground)
    t.box(1, 0, 1, 11, 3, 8, t.mix(p.stone, 3, p.bricks, 2))
    t.box(2, 0, 2, 10, 0, 7, planks)
    t.box(2, 1, 2, 10, 3, 7, "air")
    t.box(1, 4, 1, 11, 4, 9, planks)
    t.box(1, 5, 1, 11, 8, 9, p.plaster)
    t.box(2, 5, 2, 10, 8, 8, "air")
    for z in (1, 9):  # timber frame
        t.box(1, 4, z, 11, 4, z, f"{log}[axis=x]")
        t.box(1, 8, z, 11, 8, z, f"{log}[axis=x]")
        for x in (1, 4, 8, 11):
            t.box(x, 5, z, x, 7, z, f"{log}[axis=y]")
    for x in (1, 11):
        for y in (4, 8):
            t.box(x, y, 2, x, y, 8, f"{log}[axis=z]")
        t.box(x, 5, 5, x, 7, 5, f"{log}[axis=y]")
        t.box(x, 1, 9, x, 3, 9, f"{wood}_fence")
        for z in (3, 7):
            t.set(x, 6, z, "glass_pane")
        t.set(x, 2, 6, "glass_pane")
    for x in (3, 4, 8, 9):
        t.set(x, 2, 8, "glass_pane")
    for x in (2, 3, 6, 9, 10):
        t.set(x, 6, 9, "glass_pane")
        t.set(x, 6, 1, "glass_pane")
    if desert:
        t.box(1, 9, 1, 11, 9, 9, "smooth_sandstone")
        for x in range(1, 12):
            for z in range(1, 10):
                if x in (1, 11) or z in (1, 9):
                    t.set(x, 10, z, "cut_sandstone" if (x + z) % 2 else "sandstone_wall")
        for x in range(2, 11):
            t.set(x, 3, 9, f"{color if x % 2 else 'white'}_wool")
            t.set(x, 3, 10, f"{color if x % 2 else 'white'}_carpet")
        t.box(2, 3, 10, 10, 3, 10, "air")
    else:
        for i in range(6):  # gable roof, ridge along x
            y = 8 + i
            for z in range(1 + i, 10 - i):
                for x in range(1, 12):
                    if y > 8:
                        t.set(x, y, z, p.plaster if x in (1, 11) else "air")
            for x in range(13):
                if i < 5:
                    t.set(x, y, i, f"{roof}_stairs[facing=south]")
                    t.set(x, y, 10 - i, f"{roof}_stairs[facing=north]")
                else:
                    t.set(x, y, 5, f"{roof}_slab")
                    t.set(x, y - 1, 5, planks)
        for x in (1, 11):
            t.set(x, 10, 5, "glass_pane")
        t.box(11, 1, 3, 11, 13, 3, "bricks" if biome == "plains" else p.stone)
        t.set(11, 14, 3, "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    t.box(2, 8, 5, 10, 8, 5, f"{log}[axis=x]")
    for half, y in (("lower", 1), ("upper", 2)):
        t.set(6, y, 8, f"{wood}_door[facing=north,half={half},hinge=left,open=false,powered=false]")
    for x in (5, 7):  # lights under the jetty
        t.lantern(x, 3, 9, True)
    if desert:
        t.box(5, 3, 9, 7, 3, 9, f"{color}_wool")
    for z in (9, 10, 11):
        t.set(6, 0, z, path)
        t.box(6, 1, z, 6, 2, z, "air")
    # Bar
    t.box(8, 1, 2, 8, 1, 4, f"{wood}_slab[type=top]")
    t.set(8, 2, 3, "brewing_stand", {"id": "minecraft:brewing_stand"})
    t.set(8, 2, 4, "candle[candles=3,lit=true,waterlogged=false]")
    for z in (2, 3, 4):
        t.barrel(10, 1, z, "west", "village_tavern" if z == 3 else None)
        if z != 3:
            t.barrel(10, 2, z, "west")
    for x in (4, 9):  # tables
        t.set(x, 1, 6, f"{wood}_fence")
        t.set(x, 2, 6, f"{wood}_pressure_plate[powered=false]")
        t.set(x - 1, 1, 6, f"{wood}_stairs[facing=west]")
        t.set(x + 1, 1, 6, f"{wood}_stairs[facing=east]")
    t.lantern(6, 3, 5, True)
    # Stairs along the back wall
    t.box(4, 4, 2, 7, 4, 2, "air")
    for i, x in enumerate((6, 5, 4, 3)):
        t.set(x, 1 + i, 2, f"{wood}_stairs[facing=west]" if i < 3 else planks)
        if 0 < i < 3:
            t.box(x, 1, 2, x, i, 2, planks)
    t.box(4, 5, 3, 7, 5, 3, f"{wood}_fence")
    t.set(8, 5, 2, f"{wood}_fence")
    # Guest room
    for x in (8, 10):
        bed(t, color, x, 5, 7)
    t.chest(10, 5, 3, "west", f"minecraft:chests/village/village_{biome}_house")
    for x in range(4, 7):
        t.box(x, 5, 5, x, 5, 7, f"{color}_carpet")
    t.lantern(6, 7, 5, True)
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, 6, zombie, ((6, 0, 6), (5, 0, 4)))
    return t


def market_hall(biome, seed):
    """Open timber hall with two rows of counters."""
    p, color, wood, roof, ground, _ = village_look(biome)
    t = Template(11, 11, 11, seed)
    t.box(0, 0, 0, 10, 0, 10, ground)
    t.box(1, 0, 1, 9, 0, 10, t.mix(p.stone, 3, p.bricks, 2, "smooth_sandstone" if biome == "desert" else "gravel", 1))
    t.box(1, 1, 1, 9, 5, 9, "air")
    for z in (1, 5, 9):
        for x in (1, 9):
            t.box(x, 1, z, x, 5, z, f"{wood}_log[axis=y]")
        t.box(2, 5, z, 8, 5, z, f"{wood}_log[axis=x]")
        for x, f in ((2, "west"), (8, "east")):  # braces
            t.set(x, 4, z, f"{wood}_stairs[facing={f},half=top]")
        t.lantern(5, 4, z, True)
    for i in range(5):
        for z in range(11):
            t.set(i, 5 + i, z, f"{roof}_stairs[facing=east]")
            t.set(10 - i, 5 + i, z, f"{roof}_stairs[facing=west]")
        for z in (1, 9):
            if i:
                t.box(i + 1, 5 + i, z, 9 - i, 5 + i, z, p.plaster)
    for x in (1, 9):  # the posts carry the roof, not its lowest row
        for z in (1, 5, 9):
            t.set(x, 5, z, f"{wood}_log[axis=y]")
    for z in range(11):
        t.set(5, 10, z, f"{roof}_slab")
    flower = {"plains": "potted_dandelion", "taiga": "potted_red_mushroom", "savanna": "potted_acacia_sapling",
              "desert": "potted_cactus"}.get(biome, "potted_fern")
    melon = "melon" if biome in ("desert", "savanna") else "pumpkin"
    for x, back in ((3, 2), (7, 8)):
        for z0 in (2, 6):
            t.box(x, 1, z0, x, 1, z0 + 2, f"{wood}_slab[type=top]")
            for z in range(z0, z0 + 3):
                c = t.rng.choice([melon, flower, "candle[candles=3,lit=true,waterlogged=false]", f"{color}_carpet", "white_carpet"])
                t.set(x, 2, z, c)
            t.set(back, 1, z0, "hay_block[axis=z]")
            t.barrel(back, 1, z0 + 2)
    t.barrel(8, 1, 2, "up", "village_market")
    t.set(2, 1, 3, "smoker[facing=east,lit=false]", {"id": "minecraft:smoker"})
    t.set(8, 1, 7, "composter[level=2]")
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, 5)
    return t


def chicken_yard(biome, seed):
    """Vanilla villages keep every farm animal but chickens."""
    p, _, wood, roof, ground, path = village_look(biome)
    t = Template(9, 6, 8, seed)
    t.box(0, 0, 0, 8, 0, 7, ground)
    for i in range(9):
        t.set(i, 1, 0, f"{wood}_fence")
        t.set(i, 1, 6, f"{wood}_fence")
        if i < 7:
            t.set(0, 1, i, f"{wood}_fence")
            t.set(8, 1, i, f"{wood}_fence")
    t.set(4, 1, 6, f"{wood}_fence_gate[facing=south,in_wall=false,open=false,powered=false]")
    t.set(4, 0, 7, path)
    # Coop on posts with a ramp
    for x in (1, 4):
        for z in (1, 3):
            t.set(x, 1, z, f"{wood}_fence")
    t.box(1, 2, 1, 4, 3, 3, f"{wood}_planks")
    t.box(2, 3, 2, 3, 3, 2, "air")
    t.box(2, 3, 3, 3, 3, 3, "air")
    t.box(2, 2, 2, 3, 2, 2, "hay_block[axis=x]")
    for x in range(0, 6):
        t.set(x, 4, 0, f"{roof}_stairs[facing=south]")
        t.set(x, 4, 4, f"{roof}_stairs[facing=north]")
        t.box(x, 4, 1, x, 4, 3, full_block(roof))
        t.set(x, 5, 2, f"{roof}_slab")
    t.set(2, 2, 4, f"{wood}_stairs[facing=north]")
    t.set(2, 1, 5, f"{wood}_stairs[facing=north]")
    t.set(2, 1, 4, f"{wood}_planks")
    t.set(7, 1, 1, "water_cauldron[level=3]")
    t.set(7, 1, 3, "hay_block[axis=y]")
    for x, z in ((5, 5), (6, 4), (6, 2), (4, 5)):
        t.entity(x, 1, z, "chicken")
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, 4)
    return t


# A second look for the houses, so that a village is not all of one piece
SECOND = {
    "plains": ("plains_2", "minecraft:mossify_10_percent", "green", "birch"),
    "taiga": ("taiga_2", "minecraft:mossify_10_percent", "red", "dark_oak"),
    "savanna": ("savanna_2", "minecraft:empty", "yellow", "acacia"),
    "snowy": ("snowy_2", "minecraft:empty", "red", "dark_oak"),
    "desert": ("desert_2", "minecraft:empty", "orange", "acacia"),
}
PALS |= {
    "plains_2": Pal("cobblestone", "stone_brick", "stone_bricks", "birch", "dark_oak", "bricks", "coarse_dirt"),
    "taiga_2": Pal("cobblestone", "stone_brick", "stone_bricks", "dark_oak", "spruce", "white_terracotta", "coarse_dirt"),
    "savanna_2": Pal("cobblestone", "mud_brick", "mud_bricks", "acacia", "dark_oak", "yellow_terracotta", "coarse_dirt"),
    "snowy_2": Pal("cobbled_deepslate", "stone_brick", "stone_bricks", "dark_oak", "dark_oak", "stripped_spruce_wood[axis=y]", "snow_block"),
    "desert_2": Pal("sandstone", "smooth_sandstone", "cut_sandstone", "acacia", "acacia", "white_terracotta", "sand"),
}


def second(make):
    """The same building in the second look of its village."""
    def build_second(biome, *args):
        first, VILLAGE[biome] = VILLAGE[biome], SECOND[biome]
        try:
            return make(biome, *args)
        finally:
            VILLAGE[biome] = first
    return build_second


def townhouse(biome, zombie, seed):
    """Narrow and three floors high, the upper ones jut out."""
    p, color, wood, roof, ground, path = village_look(biome)
    desert = biome == "desert"
    t = Template(9, 18, 11, seed)
    planks, log = f"{wood}_planks", f"{wood}_log"
    t.box(0, 0, 0, 8, 0, 10, ground)
    t.box(1, 0, 1, 7, 3, 7, t.mix(p.stone, 3, p.bricks, 2))
    t.box(2, 0, 2, 6, 0, 6, planks)
    t.box(2, 1, 2, 6, 3, 6, "air")
    for y in (4, 8):
        t.box(1, y, 1, 7, y, 8, planks)
        t.box(1, y + 1, 1, 7, y + 3, 8, p.plaster)
        t.box(2, y + 1, 2, 6, y + 3, 7, "air")
        for x in (1, 7):
            t.box(x, y, 2, x, y, 7, f"{log}[axis=z]")
            t.set(x, y + 2, 5, "glass_pane")
        for z in (1, 8):
            t.box(1, y, z, 7, y, z, f"{log}[axis=x]")
            for x in (1, 7):
                t.box(x, y + 1, z, x, y + 3, z, f"{log}[axis=y]")
            t.box(3, y + 2, z, 5, y + 2, z, "glass_pane")
    if desert:
        t.box(1, 12, 1, 7, 12, 8, "smooth_sandstone")
        for x in range(1, 8):
            for z in range(1, 9):
                if x in (1, 7) or z in (1, 8):
                    t.set(x, 13, z, "cut_sandstone" if (x + z) % 2 else "sandstone_wall")
    else:
        for i in range(5):  # steep gable towards the street
            y = 12 + i
            for z in range(0, 10):
                if i < 4:
                    t.set(i, y, z, f"{roof}_stairs[facing=east]")
                    t.set(8 - i, y, z, f"{roof}_stairs[facing=west]")
                    if z in (1, 8):
                        t.box(i + 1, y, z, 7 - i, y, z, p.plaster if i else f"{log}[axis=x]")
                    elif 1 < z < 8:
                        t.box(i + 1, y, z, 7 - i, y, z, "air" if i else planks)
                else:
                    t.set(4, y, z, f"{roof}_slab")
        t.set(4, 13, 8, "glass_pane")
        t.box(7, 1, 3, 7, 15, 3, p.stone)
        t.set(7, 16, 3, "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    for half, y in (("lower", 1), ("upper", 2)):
        t.set(4, y, 7, f"{wood}_door[facing=north,half={half},hinge=left,open=false,powered=false]")
    for x in (2, 6):
        t.set(x, 2, 7, "glass_pane")
        t.set(x, 3, 8, f"{wood}_stairs[facing=north,half=top]")
    t.lantern(5, 3, 8, True)
    for z in (8, 9, 10):
        t.set(4, 0, z, path)
        t.box(4, 1, z, 4, 2, z, "air")
    t.box(2, 1, 2, 2, 8, 2, "ladder[facing=south,waterlogged=false]")
    # Shop, living room, bedroom
    t.box(5, 1, 4, 6, 1, 4, f"{wood}_slab[type=top]")
    t.barrel(6, 1, 2)
    t.barrel(5, 1, 2, "south")
    t.lantern(4, 3, 4, True)
    t.set(5, 5, 5, f"{wood}_fence")
    t.set(5, 6, 5, f"{color}_carpet")
    t.set(4, 5, 5, f"{wood}_stairs[facing=west]")
    t.set(6, 5, 2, "bookshelf")
    t.set(6, 6, 2, "potted_fern")
    t.chest(5, 5, 2, "south", f"minecraft:chests/village/village_{biome}_house")
    t.lantern(4, 7, 4, True)
    for x in (4, 6):
        bed(t, color, x, 9, 6)
    t.lantern(4, 11, 3, True)
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, 4, zombie, ((4, 0, 5), (4, 4, 6)))
    return t


def bakery(biome, zombie, seed):
    """Bread oven with a wide chimney, a counter towards the street, the baker's bed behind it."""
    p, color, wood, roof, ground, path = village_look(biome)
    t = Template(11, 11, 11, seed)
    t.box(0, 0, 0, 10, 0, 10, ground)
    t.box(1, 0, 1, 9, 4, 7, p.plaster)
    t.box(1, 0, 1, 9, 1, 7, t.mix(p.stone, 3, p.bricks, 2))
    t.box(2, 0, 2, 8, 0, 6, f"{wood}_planks")
    t.box(2, 1, 2, 8, 4, 6, "air")
    for x in (1, 9):
        for z in (1, 7):
            t.box(x, 1, z, x, 4, z, f"{wood}_log[axis=y]")
    for i in range(5):  # hipped roof
        for x in range(i, 11 - i):
            for z in range(i, 9 - i):
                edge = {x == i: "east", x == 10 - i: "west", z == i: "south", z == 8 - i: "north"}.get(True)
                if i == 4:
                    t.set(x, 9, z, f"{roof}_slab")
                elif edge:
                    t.set(x, 5 + i, z, f"{roof}_stairs[facing={edge}]")
                else:
                    t.set(x, 5 + i, z, "air" if i else f"{wood}_planks")
    oven = t.mix("bricks", 4, p.stone, 1)
    t.box(7, 1, 2, 9, 4, 4, oven)
    t.box(8, 5, 3, 8, 9, 3, oven)
    t.set(8, 10, 3, "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    t.set(7, 1, 3, "campfire[facing=west,lit=true,signal_fire=false,waterlogged=false]")
    t.set(7, 2, 3, "iron_trapdoor[facing=west,half=bottom,open=true,powered=false,waterlogged=false]")
    t.box(6, 1, 7, 8, 1, 7, f"{wood}_planks")  # counter in the open front
    t.box(6, 2, 7, 8, 3, 7, "air")
    t.set(6, 2, 7, "cake[bites=0]")
    t.set(8, 2, 7, "candle[candles=2,lit=true,waterlogged=false]")
    for x in range(5, 10):
        t.set(x, 4, 8, f"{color if x % 2 else 'white'}_wool")
        t.set(x, 3, 9, f"{color if x % 2 else 'white'}_wool")
    for x in (5, 9):
        t.box(x, 1, 9, x, 2, 9, f"{wood}_fence")
    for half, y in (("lower", 1), ("upper", 2)):
        t.set(3, y, 7, f"{wood}_door[facing=north,half={half},hinge=left,open=false,powered=false]")
    t.set(1, 2, 4, "glass_pane")
    t.set(4, 2, 1, "glass_pane")
    for z in (8, 9, 10):
        t.set(3, 0, z, path)
        t.box(3, 1, z, 3, 2, z, "air")
    t.set(6, 1, 2, "hay_block[axis=y]")
    t.barrel(5, 1, 2, "up", "village_mill")
    t.box(5, 1, 4, 5, 1, 5, f"{wood}_slab[type=top]")
    t.set(5, 2, 4, f"{wood}_pressure_plate[powered=false]")
    bed(t, color, 2, 1, 3)
    t.lantern(4, 4, 4, True)
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, 3, zombie, ((4, 0, 5),))
    return t


def stable(biome, seed):
    """Three boxes with horses, hay under the roof."""
    p, _, wood, roof, ground, _ = village_look(biome)
    t = Template(13, 9, 10, seed)
    t.box(0, 0, 0, 12, 0, 9, ground)
    t.box(1, 0, 1, 11, 0, 7, t.mix("coarse_dirt", 3, p.stone, 1))
    t.box(1, 1, 1, 11, 4, 7, "air")
    t.box(1, 1, 1, 11, 3, 1, f"{wood}_planks")
    for x in (1, 11):
        t.box(x, 1, 2, x, 3, 6, f"{wood}_planks")
        t.set(x, 2, 4, "glass_pane")
    for x in (1, 4, 8, 11):
        for z in (1, 6):
            t.box(x, 1, z, x, 4, z, f"{wood}_log[axis=y]")
    for z in (1, 6):
        t.box(2, 4, z, 10, 4, z, f"stripped_{wood}_log[axis=x]")
    for x in (4, 8):
        t.box(x, 1, 2, x, 1, 5, f"{wood}_fence")
    for x0, x1 in ((2, 3), (5, 7), (9, 10)):
        t.box(x0, 1, 6, x1, 1, 6, f"{wood}_fence")
        t.set(x0, 1, 6, f"{wood}_fence_gate[facing=south,in_wall=false,open=false,powered=false]")
        t.set(x1, 1, 2, "hay_block[axis=x]")
        t.entity(x0, 1, 4, "horse", Variant=t.rng.randint(0, 6) + 256 * t.rng.randint(0, 4), Tame=Byte(0))
    for i in range(4):  # gable roof, ridge along x
        for x in range(13):
            t.set(x, 4 + i, i, f"{roof}_stairs[facing=south]")
            t.set(x, 4 + i, 8 - i, f"{roof}_stairs[facing=north]")
            if 1 <= x <= 11:
                for z in range(i + 1, 8 - i):
                    if i:
                        t.set(x, 4 + i, z, f"{wood}_planks" if x in (1, 11) else "air")
    for x in range(13):
        t.set(x, 7, 4, f"{roof}_slab[type=top]")
    for x in (2, 3, 6, 9):  # hay loft on the beams
        t.set(x, 5, 3, "hay_block[axis=x]")
        t.set(x, 4, 3, f"{wood}_slab[type=top]")
    t.lantern(6, 3, 6, True)
    t.set(11, 1, 8, "water_cauldron[level=3]")
    t.barrel(1, 1, 8, "up", "village_market")
    t.set(6, 0, 9, "smooth_sandstone" if biome == "desert" else "dirt_path")
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, 6)
    return t


def greenhouse(biome, seed):
    """Glass house with beds of vegetables and a water channel."""
    p, _, wood, _, ground, path = village_look(biome)
    t = Template(9, 8, 11, seed)
    t.box(0, 0, 0, 8, 0, 10, ground)
    t.box(1, 0, 1, 7, 1, 9, t.mix(p.stone, 2, p.bricks, 3))
    t.box(1, 2, 1, 7, 3, 9, "glass")
    t.box(2, 1, 2, 6, 4, 8, "air")
    for x in (1, 7):
        for z in (1, 5, 9):
            t.box(x, 1, z, x, 3, z, f"{wood}_log[axis=y]")
    for i in range(4):  # glass roof
        for z in range(1, 10):
            for x in {1 + i, 7 - i}:
                t.set(x, 4 + i, z, f"stripped_{wood}_log[axis=x]" if z in (1, 5, 9) else "glass")
        for z in (1, 9):
            if i < 3:
                t.box(2 + i, 4 + i, z, 6 - i, 4 + i, z, "glass")
        for z in range(2, 9):
            if i < 3:
                t.box(2 + i, 4 + i, z, 6 - i, 4 + i, z, "air")
    crops = ("wheat", "carrots", "potatoes", "beetroots")
    for x in (2, 3, 5, 6):
        for z in range(2, 8):
            if x in (2, 6):
                t.set(x, 0, z, "farmland[moisture=7]")
                crop = crops[(x > 4) * 2 + (z > 4)]
                t.set(x, 1, z, f"{crop}[age={t.rng.randint(1, 3) if crop == 'beetroots' else t.rng.randint(3, 7)}]")
            else:
                t.set(x, 0, z, "water[level=0]" if z in (3, 6) else p.bricks)
    t.box(4, 0, 2, 4, 0, 8, p.bricks)
    t.set(2, 1, 8, "composter[level=5]")
    t.barrel(6, 1, 8, "up", "village_market")
    for half, y in (("lower", 1), ("upper", 2)):
        t.set(4, y, 9, f"{wood}_door[facing=north,half={half},hinge=left,open=false,powered=false]")
    t.lantern(4, 5, 5, True)
    t.set(4, 6, 5, "iron_chain[axis=y,waterlogged=false]")
    t.set(4, 0, 10, path)
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, 4)
    return t


def apiary(biome, seed):
    """Beehives between flowers, with a small shed for the honey."""
    p, _, wood, roof, ground, path = village_look(biome)
    t = Template(9, 6, 9, seed)
    t.box(0, 0, 0, 8, 0, 8, "grass_block[snowy=false]")
    t.box(0, 0, 8, 8, 0, 8, ground)
    for i in range(9):
        for x, z in ((i, 0), (0, i), (8, i), (i, 7)):
            if z < 8 and not (z == 7 and x == 4):
                t.set(x, 1, z, f"{wood}_fence")
    t.set(4, 1, 7, f"{wood}_fence_gate[facing=south,in_wall=false,open=false,powered=false]")
    t.box(4, 0, 4, 4, 0, 8, path)
    for x, h in ((1, 1), (3, 2), (5, 1)):
        t.box(x, 1, 2, x, h, 2, f"{wood}_log[axis=y]")
        t.set(x, h + 1, 2, f"beehive[facing=south,honey_level={t.rng.randint(1, 5)}]", {"id": "minecraft:beehive"})
        t.set(x, h + 2, 2, f"{roof}_slab")
    for x in (6, 7):
        t.box(x, 1, 1, x, 2, 1, f"{wood}_planks")
        t.set(x, 3, 1, f"{roof}_slab")
        t.set(x, 3, 2, f"{roof}_slab")
    t.barrel(6, 1, 2, "south", "village_apiary")
    t.set(7, 1, 2, "crafting_table")
    for x, z in ((2, 4), (5, 5), (3, 5)):
        t.entity(x, 2, z, "bee")
    for x in range(1, 8):
        for z in range(3, 7):
            if x != 4 and t.chance(0.75):
                t.set(x, 1, z, t.rng.choice(["poppy", "cornflower", "dandelion", "oxeye_daisy", "azure_bluet"]))
    t.lantern(8, 2, 7)
    t.lantern(0, 2, 7)
    if biome == "snowy":
        snow(t)
    village_jigsaws(t, biome, 4)
    return t


def decor(biome, kind, seed):
    """Small things on the squares and along the streets: 3x3, stands on the ground, connector below its middle."""
    p, color, wood, roof, _, _ = village_look(biome)
    t = Template(3, 4, 3, seed)
    if kind == "bench":
        middle = f"{wood}_stairs[facing=north]"
        for x, f in ((0, "west"), (2, "east")):
            t.set(x, 0, 1, f"{wood}_stairs[facing=north]")
        t.lantern(0, 0, 0)
    elif kind == "cart":
        middle = "hay_block[axis=x]"
        for x in (0, 2):
            t.trapdoor(1, 0, x, wood, "north" if x == 0 else "south")
        t.set(0, 0, 1, "hay_block[axis=x]")
        t.set(0, 1, 1, "hay_block[axis=z]")
        t.set(1, 1, 1, f"{color}_carpet")
        t.set(2, 0, 1, f"{wood}_fence")
    elif kind == "barrels":
        middle = "barrel[facing=up,open=false]"
        t.barrel(0, 0, 1, "south")
        t.barrel(1, 0, 0)
        t.barrel(1, 1, 1, "east")
        t.lantern(0, 1, 1)
    elif kind == "woodpile":
        middle = f"{wood}_log[axis=x]"
        for x in (0, 2):
            t.set(x, 0, 1, middle)
        for x in (0, 1):
            t.set(x, 1, 1, middle)
        t.set(2, 0, 2, f"stripped_{wood}_log[axis=y]")
    elif kind == "planter":
        middle = "moss_block"
        for x, z, f in ((0, 1, "west"), (2, 1, "east"), (1, 0, "north"), (1, 2, "south")):
            t.trapdoor(x, 0, z, wood, f)
        t.set(1, 1, 1, "flowering_azalea" if biome in ("plains", "savanna") else "azalea")
    elif kind == "campsite":
        middle = "campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]"
        t.set(0, 0, 1, f"stripped_{wood}_log[axis=z]")
        t.set(2, 0, 1, f"{wood}_stairs[facing=east]")
    else:  # training dummy
        middle = f"{wood}_fence"
        t.set(1, 1, 1, "hay_block[axis=y]")
        t.set(0, 1, 1, f"{wood}_fence")
        t.set(2, 1, 1, f"{wood}_fence")
        t.set(1, 2, 1, "carved_pumpkin[facing=south]")
    t.jigsaw(1, 0, 1, "down", "minecraft:bottom", "minecraft:bottom", "minecraft:empty", f"minecraft:{middle}")
    return t


HOUSES = (("cottage", cottage), ("cottage_2", second(cottage)), ("townhouse", townhouse), ("townhouse_2", second(townhouse)),
          ("bakery", bakery), ("windmill", windmill), ("tavern", tavern), ("tavern_2", second(tavern)))
DECOR = ("bench", "cart", "barrels", "dummy", "woodpile", "planter", "campsite")


# ---------------------------------------------------------------- loot

def item(name, weight, lo=1, hi=1, enchant=False):
    e = {"type": "minecraft:item", "name": f"minecraft:{name}", "weight": weight}
    if hi > 1:
        e["modifier"] = {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}
    elif enchant:
        e["modifier"] = {"type": "minecraft:enchant_randomly", "options": "#minecraft:on_random_loot"}
    return e


def table(kind, *pools):
    return {"type": f"minecraft:{kind}", "pools": [
        {"rolls": r if isinstance(r, int) else {"type": "minecraft:uniform", "min": r[0], "max": r[1]}, "entries": e}
        for r, e in pools]}


KEYS = {  # item, name, colour
    "hard": ("trial_key", "Schlüssel der Burg", "dark_purple"),
    "tomb": ("trial_key", "Schlüssel des Grabes", "gold"),
    "bog": ("trial_key", "Schlüssel des Sumpfes", "green"),
    "frost": ("trial_key", "Schlüssel der Gruft", "aqua"),
    "nightmare_bone": ("ominous_trial_key", "Siegel der Knochen", "white"),
    "nightmare_ember": ("ominous_trial_key", "Siegel der Glut", "red"),
    "nightmare_throne": ("ominous_trial_key", "Siegel des Albtraums", "dark_red"),
    "easy": ("trial_key", "Schlüssel der Kapelle", "gray"),
    "mine": ("trial_key", "Schlüssel des Steigers", "gray"),
    "cellar": ("trial_key", "Schlüssel der Räuber", "gray"),
    "nest": ("trial_key", "Schlüssel des Nestes", "white"),
    "copper": ("trial_key", "Schlüssel der Sternwarte", "gold"),
    "cult": ("trial_key", "Schlüssel des Kultes", "red"),
    "forge": ("trial_key", "Schlüssel der Schmiede", "gold"),
    "void_star": ("ominous_trial_key", "Siegel der Sterne", "light_purple"),
    "void_shade": ("ominous_trial_key", "Siegel der Schatten", "dark_gray"),
    "void_throne": ("ominous_trial_key", "Siegel der Leere", "dark_purple"),
    "abyss_tide": ("ominous_trial_key", "Siegel der Flut", "aqua"),
    "abyss_echo": ("ominous_trial_key", "Siegel des Echos", "dark_aqua"),
    "abyss_throne": ("ominous_trial_key", "Siegel der Tiefe", "dark_blue"),
}


def key_item(key):
    """A vault compares item and components exactly, so the spawner's loot table uses the same ones."""
    item_id, name, color = KEYS[key]
    return {"id": f"minecraft:{item_id}", "count": 1, "components": {
        "minecraft:custom_data": {"dungeon": key},
        "minecraft:custom_name": {"text": name, "color": color, "italic": Byte(0)}}}


def key_table(key):
    stack = key_item(key)
    stack["components"]["minecraft:custom_name"]["italic"] = False
    return {"type": "minecraft:chest", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": stack["id"], "modifier": {
        "type": "minecraft:set_components", "components": stack["components"]}}]}]}


def relic(name, title, weight=1, **enchantments):
    """Named gear, partly above the levels of the enchanting table."""
    return {"type": "minecraft:item", "name": f"minecraft:{name}", "weight": weight, "modifier": {
        "type": "minecraft:set_components", "components": {
            "minecraft:custom_name": {"text": title, "color": "light_purple", "italic": False},
            "minecraft:enchantments": {f"minecraft:{k}": v for k, v in enchantments.items()}}}}


PIECES = {"helmet": "head", "chestplate": "chest", "leggings": "legs", "boots": "feet"}
# Gear that only the vaults give, one set per tier. Each set is the armour the next tier asks for (see ARMOR).
# material, armour, toughness, knockback resistance, durability, extra health per piece, protection, sword: damage, sharpness, bow: power
SETS = {
    1: ("iron", "der Grubenwacht", (2, 6, 5, 2), 0, 0, (250, 360, 340, 290), 1, 3, 5, 3, 3),
    2: ("diamond", "der Runenwacht", (3, 8, 6, 3), 2, 0, (550, 800, 740, 640), 2, 4, 6, 5, 5),
    3: ("netherite", "der Schattenwacht", (3, 8, 6, 3), 3, 0.1, (900, 1300, 1200, 1050), 2, 5, 7, 6, 6),
    4: ("netherite", "der Albtraumwacht", (3, 8, 6, 3), 3, 0.1, (1300, 1900, 1750, 1500), 3, 6, 8, 7, 7),
}


def set_pools(tier):
    """Three sure finds: helmet or chestplate, leggings or boots, sword or bow."""
    material, title, armor, toughness, steady, durability, health, protection, damage, sharpness, power = SETS[tier]

    def gear(name, label, slot, attributes, max_damage=None, **enchantments):
        e = relic(name, f"{label} {title}", unbreaking=3, mending=1, **enchantments)
        c = e["modifier"]["components"]
        if attributes:  # replaces the item's own attributes, so these must be complete
            c["minecraft:attribute_modifiers"] = [
                {"type": f"minecraft:{kind}", "id": id, "amount": amount, "operation": "add_value", "slot": slot}
                for kind, id, amount in attributes if amount]
        if max_damage:
            c["minecraft:max_damage"] = max_damage
        return e

    def piece(i, label):
        kind = list(PIECES)[i]
        # The id differs per piece: equal ids would not add up
        return gear(f"{material}_{kind}", label, PIECES[kind], [
            ("armor", f"minecraft:armor.{kind}", armor[i]), ("armor_toughness", f"minecraft:armor.{kind}", toughness),
            ("knockback_resistance", f"minecraft:armor.{kind}", steady), ("max_health", f"{NS}:health.{kind}", health)],
            durability[i], protection=protection)

    sword = gear(f"{material}_sword", "Klinge", "mainhand", [
        ("attack_damage", "minecraft:base_attack_damage", damage), ("attack_speed", "minecraft:base_attack_speed", -2.2)], sharpness=sharpness)
    return [rolls(1, piece(0, "Helm"), piece(1, "Brustpanzer")), rolls(1, piece(2, "Beinschutz"), piece(3, "Stiefel")),
            rolls(1, sword, gear("bow", "Bogen", None, None, power=power))]


def trial(key, total, per_player, at_once, *mobs, ticks=25):
    """mobs: (weight, id, equipment or None, extra entity data)."""
    return {
        "spawn_range": 5, "total_mobs": float(total), "total_mobs_added_per_player": float(per_player),
        "simultaneous_mobs": float(at_once), "simultaneous_mobs_added_per_player": 1.5, "ticks_between_spawn": ticks,
        "loot_tables_to_eject": [{"data": f"{NS}:spawners/dungeon_key_{key}", "weight": 1}],
        "spawn_potentials": [{"weight": w, "data": {
            "entity": {"id": f"minecraft:{mob}", **extra},
            **({"equipment": {"loot_table": f"{NS}:equipment/{gear}", "slot_drop_chances": 0.0}} if gear else {})}}
            for w, mob, gear, extra in mobs]}


def tough(health, damage=None, **extra):
    """Stronger than the game's own. Mobs with extra data get no gear of their own, so the ones with weapons need a table."""
    attributes = [{"id": "minecraft:max_health", "base": float(health)}]
    if damage:
        attributes.append({"id": "minecraft:attack_damage", "base": float(damage)})
    return {"Health": float(health), "attributes": attributes, **extra}


# Easy: stone weapons and leather do. Normal: iron armour. Hard: diamond. Hardcore: enchanted netherite.
# More base damage also wears the armour down faster (a quarter of each hit, per piece).
HARD, HARDCORE = tough(30, 6), tough(36, 6)
GIANT = tough(80, 8, CustomName="Koloss", attributes=[
    {"id": "minecraft:max_health", "base": 80.0}, {"id": "minecraft:attack_damage", "base": 8.0}, {"id": "minecraft:scale", "base": 1.5},
    {"id": "minecraft:knockback_resistance", "base": 0.8}, {"id": "minecraft:movement_speed", "base": 0.25}])
TRIALS = {
    "easy": trial("easy", 6, 2, 2, (3, "zombie", None, {}), (1, "spider", None, {}), ticks=40),
    "mine": trial("mine", 6, 2, 2, (3, "zombie", None, {}), (1, "skeleton", None, {}), (1, "silverfish", None, {}), ticks=40),
    "cellar": trial("cellar", 5, 2, 2, (2, "zombie", None, {}), (1, "pillager", None, {}), ticks=50),
    "tomb": trial("tomb", 11, 4, 3, (3, "husk", "normal_fighter", {}), (2, "parched", "normal_archer", {})),
    "bog": trial("bog", 11, 4, 3, (3, "bogged", "normal_archer", {}), (2, "zombie", "normal_fighter", {}), (1, "witch", None, {})),
    "nest": trial("nest", 14, 5, 4, (3, "cave_spider", None, {}), (3, "spider", None, tough(24, 4))),
    "copper": trial("copper", 11, 4, 3, (3, "zombie", "normal_fighter", {}), (2, "skeleton", "normal_archer", {}), (1, "breeze", None, {})),
    "hard": trial("hard", 15, 5, 5, (3, "zombie", "hard_fighter", HARD), (2, "skeleton", "hard_archer", tough(30)),
                  (2, "wither_skeleton", "hard_fighter", HARD)),
    "frost": trial("frost", 15, 5, 5, (3, "stray", "hard_archer", tough(30)), (3, "zombie", "hard_fighter", HARD)),
    "cult": trial("cult", 13, 5, 4, (4, "vindicator", "hard_axe", tough(30)), (2, "witch", None, {}), (1, "evoker", None, {}), (2, "pillager", None, {})),
    "forge": trial("forge", 15, 5, 5, (3, "blaze", None, tough(28)), (3, "wither_skeleton", "hard_fighter", HARD), (1, "magma_cube", None, {"Size": 2})),
    "nightmare_bone": trial("nightmare_bone", 14, 5, 5, (3, "wither_skeleton", "nightmare_fighter", HARDCORE),
                            (3, "skeleton", "nightmare_archer", tough(36)), (1, "stray", "nightmare_archer", tough(36))),
    "nightmare_ember": trial("nightmare_ember", 14, 5, 5, (3, "blaze", None, tough(32, 6)), (2, "magma_cube", None, {"Size": 2}),
                             (2, "piglin_brute", "nightmare_axe", tough(45, IsImmuneToZombification=True))),
    "nightmare_throne": trial("nightmare_throne", 18, 6, 5, (3, "vindicator", "nightmare_axe", tough(36)), (2, "breeze", None, tough(36)),
                              (2, "wither_skeleton", "nightmare_fighter", HARDCORE), (1, "evoker", None, tough(36)), (1, "ravager", None, {}),
                              (1, "zombie", "nightmare_fighter", GIANT)),
    "void_star": trial("void_star", 14, 5, 5, (2, "breeze", None, tough(36)), (3, "stray", "nightmare_archer", tough(36)), (2, "shulker", None, tough(32)),
                       (2, "zombie", "nightmare_fighter", HARDCORE)),
    "void_shade": trial("void_shade", 14, 5, 5, (4, "wither_skeleton", "nightmare_fighter", HARDCORE), (1, "illusioner", "nightmare_archer", tough(36)),
                        (2, "vindicator", "nightmare_axe", tough(36))),
    "void_throne": trial("void_throne", 18, 6, 5, (3, "wither_skeleton", "nightmare_fighter", HARDCORE), (2, "shulker", None, tough(32)),
                         (2, "breeze", None, tough(36)), (1, "illusioner", "nightmare_archer", tough(36)), (1, "evoker", None, tough(36)),
                         (1, "zombie", "nightmare_fighter", GIANT)),
    "abyss_tide": trial("abyss_tide", 14, 5, 5, (4, "drowned", "nightmare_trident", HARDCORE), (3, "bogged", "nightmare_archer", tough(36))),
    "abyss_echo": trial("abyss_echo", 14, 5, 5, (3, "zombie", "nightmare_fighter", HARDCORE), (3, "skeleton", "nightmare_archer", tough(36)),
                        (2, "cave_spider", None, tough(28, 5))),
    "abyss_throne": trial("abyss_throne", 18, 6, 5, (3, "drowned", "nightmare_trident", HARDCORE), (2, "bogged", "nightmare_archer", tough(36)),
                          (1, "ravager", None, {}), (1, "evoker", None, tough(36)), (1, "drowned", "nightmare_fighter", GIANT)),
}
TRIALS = {f"dungeon_{k}": v for k, v in TRIALS.items()}

LOOT = {
    "chests/ruin": table("chest", ((3, 6), [
        item("bread", 12, 1, 4), item("apple", 10, 1, 3), item("coal", 12, 2, 6), item("arrow", 12, 3, 10),
        item("iron_nugget", 10, 3, 12), item("iron_ingot", 8, 1, 3), item("string", 8, 1, 4), item("emerald", 5, 1, 2),
        item("spyglass", 3), item("compass", 3), item("map", 4), item("copper_ingot", 8, 2, 6), item("gold_nugget", 8, 2, 8)]),
        (1, [item("stone_sword", 5), item("bow", 4), item("iron_axe", 2), item("shield", 2), item("chainmail_helmet", 2),
             item("name_tag", 2), item("saddle", 2), item("book", 3, enchant=True)])),
    "chests/farm": table("chest", ((3, 5), [
        item("wheat", 12, 3, 9), item("wheat_seeds", 8, 2, 8), item("potato", 10, 2, 6), item("carrot", 10, 2, 6),
        item("beetroot_seeds", 6, 1, 5), item("pumpkin_seeds", 5, 1, 4), item("melon_seeds", 5, 1, 4), item("bone_meal", 8, 2, 6),
        item("leather", 6, 1, 4), item("lead", 4), item("iron_hoe", 3), item("bucket", 4), item("emerald", 3, 1, 2)])),
    "chests/village_mill": table("chest", ((3, 5), [
        item("wheat", 14, 4, 12), item("bread", 12, 2, 5), item("wheat_seeds", 8, 3, 9), item("bone_meal", 8, 2, 6),
        item("cookie", 6, 2, 6), item("cake", 2), item("emerald", 5, 1, 3)])),
    "chests/village_tower": table("chest", ((2, 4), [
        item("spyglass", 5), item("arrow", 12, 4, 12), item("map", 5), item("emerald", 8, 1, 4), item("firework_rocket", 8, 2, 6),
        item("gold_ingot", 5, 1, 3), item("book", 4, enchant=True)])),
    "chests/village_tavern": table("chest", ((3, 6), [
        item("bread", 12, 1, 4), item("cooked_mutton", 8, 1, 3), item("baked_potato", 10, 2, 5), item("honey_bottle", 6, 1, 3),
        item("glass_bottle", 8, 1, 4), item("sweet_berries", 6, 2, 6), item("emerald", 6, 1, 4), item("golden_carrot", 3, 1, 3),
        item("music_disc_wait", 1)])),
    "chests/village_apiary": table("chest", ((2, 4), [
        item("honey_bottle", 10, 1, 4), item("honeycomb", 10, 2, 6), item("glass_bottle", 6, 1, 4), item("candle", 6, 1, 4),
        item("shears", 3), item("emerald", 5, 1, 3)])),
    "chests/village_market": table("chest", ((3, 5), [
        item("apple", 10, 1, 4), item("carrot", 10, 2, 6), item("potato", 10, 2, 6), item("melon_slice", 8, 2, 6),
        item("emerald", 8, 1, 4), item("leather", 6, 1, 4), item("lead", 3), item("name_tag", 2), item("saddle", 2)])),
    # Chests outside the vaults hold supplies only, nothing better than what the dungeon asks for: whoever sneaks in
    # and runs gains little. treasure_easy and treasure_hard are also named by chests in older worlds.
    "chests/dungeon_easy": table("chest", ((3, 6), [
        item("bread", 14, 1, 3), item("apple", 10, 1, 3), item("iron_ingot", 12, 1, 5), item("gold_ingot", 7, 1, 3),
        item("redstone", 6, 4, 9), item("lapis_lazuli", 6, 2, 7), item("bone", 8, 2, 6), item("arrow", 10, 4, 12),
        item("ender_pearl", 3), item("golden_apple", 2), item("iron_pickaxe", 3),
        item("book", 6, enchant=True)])),
    "chests/treasure_easy": table("chest", ((4, 6), [
        item("diamond", 5, 1, 2), item("iron_ingot", 14, 4, 9), item("gold_ingot", 10, 2, 6), item("emerald", 8, 2, 5),
        item("ender_pearl", 6, 1, 2), item("experience_bottle", 6, 2, 5), item("golden_apple", 5), item("saddle", 3)]),
        (1, [item("iron_sword", 4, enchant=True), item("iron_chestplate", 4, enchant=True), item("bow", 4, enchant=True),
             item("iron_helmet", 3, enchant=True), item("iron_boots", 3, enchant=True), item("iron_pickaxe", 3, enchant=True),
             item("book", 4, enchant=True), item("music_disc_13", 1), item("music_disc_cat", 1)])),
    "chests/dungeon_normal": table("chest", ((3, 6), [
        item("cooked_beef", 12, 2, 5), item("iron_ingot", 12, 2, 6), item("gold_ingot", 8, 2, 5), item("redstone", 6, 4, 12),
        item("lapis_lazuli", 6, 4, 10), item("arrow", 10, 8, 16), item("ender_pearl", 4, 1, 2), item("experience_bottle", 6, 1, 4),
        item("golden_apple", 2), item("iron_axe", 2, enchant=True), item("iron_leggings", 2, enchant=True), item("book", 6, enchant=True)])),
    "chests/treasure_normal": table("chest", ((4, 6), [
        item("diamond", 12, 2, 5), item("gold_ingot", 10, 4, 10), item("emerald", 8, 4, 9), item("ender_pearl", 6, 1, 4),
        item("experience_bottle", 8, 4, 10), item("golden_apple", 6, 1, 2), item("obsidian", 5, 3, 8), item("iron_block", 6, 1, 2)]),
        (1, [item("diamond_sword", 2, enchant=True), item("diamond_helmet", 2, enchant=True), item("diamond_boots", 2, enchant=True),
             item("diamond_pickaxe", 2, enchant=True), item("bow", 3, enchant=True), item("book", 5, enchant=True)])),
    "chests/dungeon_hard": table("chest", ((4, 6), [
        item("golden_carrot", 10, 2, 6), item("iron_ingot", 10, 4, 10), item("gold_ingot", 10, 3, 8),
        item("emerald", 6, 2, 6), item("ender_pearl", 6, 1, 3), item("experience_bottle", 8, 3, 8), item("golden_apple", 4),
        item("obsidian", 5, 2, 6), item("spectral_arrow", 6, 6, 16),
        item("book", 8, enchant=True)])),
    "chests/treasure_hard": table("chest", ((5, 7), [
        item("diamond", 12, 3, 7), item("gold_block", 5, 1, 2), item("emerald", 8, 5, 12), item("experience_bottle", 8, 6, 14),
        item("golden_apple", 7, 1, 3), item("ender_pearl", 6, 2, 5), item("ancient_debris", 3), item("netherite_scrap", 4, 1, 2)]),
        (2, [item("diamond_sword", 4, enchant=True), item("diamond_chestplate", 3, enchant=True), item("diamond_helmet", 3, enchant=True),
             item("diamond_pickaxe", 3, enchant=True), item("book", 6, enchant=True), item("enchanted_golden_apple", 1),
             item("totem_of_undying", 1), item("music_disc_otherside", 1), item("trident", 1)])),
    "archaeology/dungeon_tomb": table("archaeology", (1, [
        item("emerald", 4), item("gold_ingot", 5), item("diamond", 1), item("archer_pottery_sherd", 2), item("miner_pottery_sherd", 2),
        item("prize_pottery_sherd", 2), item("skull_pottery_sherd", 2), item("brush", 1)])),
    "chests/dungeon_supplies": table("chest", ((5, 7), [
        item("golden_carrot", 10, 4, 10), item("cooked_beef", 10, 4, 10), item("arrow", 12, 16, 32), item("golden_apple", 5, 1, 2),
        item("shield", 2), item("ender_pearl", 3, 1, 2), item("torch", 6, 8, 16)])),
    # Gear of the monsters from the spawners
    "equipment/easy_fighter": table("equipment", (1, [item("iron_sword", 1), item("stone_axe", 2)]), (1, [
        item("leather_chestplate", 2), item("chainmail_helmet", 1), {"type": "minecraft:empty", "weight": 2}])),  # older worlds
    "equipment/normal_fighter": table("equipment", (1, [item("iron_sword", 3), item("stone_sword", 2)]), (1, [
        item("iron_helmet", 1), item("chainmail_helmet", 2)]), (1, [item("chainmail_chestplate", 2), item("iron_chestplate", 1)])),
    "equipment/normal_archer": table("equipment", (1, [item("bow", 1)]), (1, [item("chainmail_helmet", 2), item("iron_helmet", 1)]),
                                     (1, [item("chainmail_chestplate", 1), {"type": "minecraft:empty", "weight": 1}])),
    "equipment/hard_axe": table("equipment", (1, [item("iron_axe", 2), item("diamond_axe", 1)])),
    "equipment/nightmare_trident": table("equipment", (1, [item("trident", 1)]), (1, [item("diamond_helmet", 1)]),
                                         (1, [item("diamond_chestplate", 1, enchant=True)])),
    "equipment/hard_fighter": table("equipment", (1, [item("iron_sword", 3), item("diamond_sword", 1), item("iron_axe", 2)]),
                                    (1, [item("iron_helmet", 3), item("diamond_helmet", 1)]),
                                    (1, [item("iron_chestplate", 3), item("chainmail_chestplate", 2)]),
                                    (1, [item("iron_leggings", 1), item("chainmail_leggings", 2)])),
    "equipment/hard_archer": table("equipment", (1, [item("bow", 1, enchant=True)]), (1, [item("iron_helmet", 1)]),
                                   (1, [item("chainmail_chestplate", 2), item("iron_chestplate", 1)])),
    "equipment/nightmare_fighter": table("equipment", (1, [item("diamond_sword", 2, enchant=True), item("netherite_sword", 1)]),
                                         (1, [item("diamond_helmet", 1)]), (1, [item("diamond_chestplate", 1, enchant=True)]),
                                         (1, [item("diamond_leggings", 1)])),
    "equipment/nightmare_archer": table("equipment", (1, [relic("bow", "Knochenbogen", power=2, punch=1)]),
                                        (1, [item("diamond_helmet", 1)]), (1, [item("diamond_chestplate", 1)])),
    "equipment/nightmare_axe": table("equipment", (1, [relic("diamond_axe", "Henkersbeil", sharpness=2)])),
}
TREASURE = {k: LOOT[f"chests/treasure_{k}"]["pools"] for k in ("easy", "normal", "hard")}


def vault_table(*pools):
    return {"type": "minecraft:chest", "pools": [*pools]}


def rolls(n, *entries):
    return table("chest", (n, list(entries)))["pools"][0]


LOOT |= {f"spawners/dungeon_key_{k}": key_table(k) for k in KEYS} | {
    "chests/dungeon_vault_hard": vault_table(*TREASURE["hard"], rolls(1, item("diamond_block", 2), item("netherite_scrap", 3, 1, 2),
                                                                    item("totem_of_undying", 1))),
    "chests/dungeon_vault_easy": vault_table(*TREASURE["easy"]),
    "chests/dungeon_vault_mine": vault_table(*TREASURE["easy"], rolls(1, item("raw_iron_block", 4, 1, 2), item("coal_block", 4, 2, 5),
        item("iron_pickaxe", 3, enchant=True), item("raw_gold", 3, 3, 8))),
    "chests/dungeon_vault_cellar": vault_table(*TREASURE["easy"], rolls(1, item("emerald", 5, 4, 10), item("crossbow", 3, enchant=True),
        item("gold_ingot", 4, 3, 8), item("shield", 2))),
    "chests/dungeon_vault_tomb": vault_table(*TREASURE["normal"], rolls(1, item("gold_block", 5, 1, 3), item("diamond", 4, 2, 4),
        item("dune_armor_trim_smithing_template", 2), item("golden_apple", 4, 1, 2))),
    "chests/dungeon_vault_bog": vault_table(*TREASURE["normal"], rolls(1, item("slime_ball", 5, 6, 16), item("diamond", 4, 2, 4),
        item("wild_armor_trim_smithing_template", 2), item("totem_of_undying", 1), item("emerald_block", 4, 1, 2))),
    "chests/dungeon_vault_nest": vault_table(*TREASURE["normal"], rolls(1, item("cobweb", 4, 4, 10), item("diamond", 4, 2, 4),
        relic("leather_boots", "Spinnenläufer", 2, feather_falling=4, protection=3, unbreaking=3), item("string", 4, 12, 32))),
    "chests/dungeon_vault_copper": vault_table(*TREASURE["normal"], rolls(1, item("copper_block", 5, 4, 12), item("diamond", 4, 2, 4),
        item("wind_charge", 4, 6, 16), item("spyglass", 2), item("music_disc_creator", 1))),
    "chests/dungeon_vault_cult": vault_table(*TREASURE["hard"], rolls(1, item("totem_of_undying", 3), item("diamond_block", 2),
        relic("diamond_axe", "Blutzoll", 2, sharpness=5, looting=3, unbreaking=3, mending=1), item("vex_armor_trim_smithing_template", 2))),
    "chests/dungeon_vault_forge": vault_table(*TREASURE["hard"], rolls(1, item("netherite_scrap", 4, 1, 2), item("diamond_block", 2),
        relic("diamond_pickaxe", "Glutpicke", 2, efficiency=5, fortune=3, unbreaking=3, mending=1),
        item("netherite_upgrade_smithing_template", 2), item("blaze_rod", 3, 4, 10))),
    "chests/dungeon_vault_frost": vault_table(*TREASURE["hard"], rolls(1, item("blue_ice", 4, 8, 16), item("diamond_block", 2),
        relic("diamond_boots", "Frostläufer", 2, frost_walker=2, protection=4, feather_falling=4, unbreaking=3, mending=1),
        item("host_armor_trim_smithing_template", 2))),
    # The wings: strong gear. The throne: one of the named relics for certain
    "chests/dungeon_vault_nightmare_bone": vault_table(
        rolls(1, relic("bow", "Rippenbrecher", 2, power=6, flame=1, punch=2, unbreaking=3, mending=1),
              relic("netherite_boots", "Schritte der Toten", 2, protection=5, soul_speed=3, depth_strider=3, feather_falling=5, unbreaking=3, mending=1),
              relic("diamond_helmet", "Knochenkrone", 3, protection=5, respiration=3, aqua_affinity=1, unbreaking=3, mending=1)),
        rolls(4, item("diamond", 10, 5, 10), item("netherite_scrap", 6, 1, 3), item("golden_apple", 8, 2, 4), item("experience_bottle", 8, 10, 20),
              item("wither_skeleton_skull", 2), item("totem_of_undying", 2), item("emerald_block", 6, 2, 4))),
    "chests/dungeon_vault_nightmare_ember": vault_table(
        rolls(1, relic("netherite_axe", "Glutspalter", 2, sharpness=6, efficiency=5, unbreaking=3, mending=1),
              relic("netherite_leggings", "Aschewandler", 2, protection=5, swift_sneak=3, unbreaking=3, mending=1),
              relic("crossbow", "Feuerspucker", 3, quick_charge=4, multishot=1, unbreaking=3, mending=1)),
        rolls(4, item("gold_block", 8, 3, 6), item("netherite_scrap", 6, 1, 3), item("diamond", 10, 5, 10), item("blaze_rod", 6, 6, 12),
              item("ancient_debris", 5, 1, 2), item("enchanted_golden_apple", 2), item("experience_bottle", 8, 10, 20))),
    "chests/dungeon_vault_nightmare_throne": vault_table(
        rolls(1, relic("netherite_sword", "Albtraumklinge", 3, sharpness=7, looting=4, sweeping_edge=3, fire_aspect=2, unbreaking=4, mending=1),
              relic("netherite_pickaxe", "Tiefenfresser", 3, efficiency=7, fortune=4, unbreaking=4, mending=1),
              relic("netherite_chestplate", "Panzer des Schlaflosen", 3, protection=6, thorns=3, unbreaking=4, mending=1),
              relic("mace", "Der letzte Traum", 2, density=6, wind_burst=3, unbreaking=4, mending=1),
              relic("elytra", "Schwingen der Nacht", 2, unbreaking=5, mending=1)),
        rolls(1, item("netherite_ingot", 1, 2, 4)),
        rolls(5, item("diamond_block", 10, 2, 5), item("enchanted_golden_apple", 5, 1, 2), item("totem_of_undying", 5),
              item("netherite_upgrade_smithing_template", 5), item("heavy_core", 1), item("silence_armor_trim_smithing_template", 2),
              item("music_disc_pigstep", 2), item("experience_bottle", 8, 24, 48))),
}
WING_LOOT = LOOT["chests/dungeon_vault_nightmare_bone"]["pools"][1:]
THRONE_LOOT = LOOT["chests/dungeon_vault_nightmare_throne"]["pools"][1:]
LOOT |= {
    "chests/dungeon_vault_void_star": vault_table(
        rolls(1, relic("bow", "Sternenfänger", 2, power=7, infinity=1, unbreaking=4),
              relic("netherite_helmet", "Himmelskrone", 2, protection=5, respiration=4, aqua_affinity=1, unbreaking=3, mending=1),
              relic("diamond_pickaxe", "Kometensplitter", 3, efficiency=6, silk_touch=1, unbreaking=3, mending=1)), *WING_LOOT),
    "chests/dungeon_vault_void_shade": vault_table(
        rolls(1, relic("netherite_sword", "Schattenschnitt", 2, smite=7, looting=3, sweeping_edge=3, unbreaking=3, mending=1),
              relic("netherite_boots", "Leisetreter", 2, protection=5, feather_falling=6, depth_strider=3, unbreaking=3, mending=1),
              relic("shield", "Nachtwall", 3, unbreaking=5, mending=1)), *WING_LOOT),
    "chests/dungeon_vault_void_throne": vault_table(
        rolls(1, relic("elytra", "Schwingen der Leere", 3, protection=3, unbreaking=5, mending=1),
              relic("netherite_axe", "Weltenspalter", 3, sharpness=7, efficiency=7, unbreaking=4, mending=1),
              relic("netherite_leggings", "Beinschienen der Leere", 3, protection=6, swift_sneak=4, unbreaking=4, mending=1),
              relic("netherite_sword", "Ende aller Dinge", 2, sharpness=7, knockback=2, looting=5, sweeping_edge=3, unbreaking=4, mending=1)),
        *THRONE_LOOT),
    "chests/dungeon_vault_abyss_tide": vault_table(
        rolls(1, relic("trident", "Gezeitenruf", 3, impaling=6, loyalty=3, channeling=1, unbreaking=3, mending=1),
              relic("netherite_helmet", "Taucherkrone", 2, protection=5, respiration=5, aqua_affinity=1, unbreaking=3, mending=1),
              relic("fishing_rod", "Fang der Tiefe", 2, luck_of_the_sea=5, lure=4, unbreaking=4, mending=1)), *WING_LOOT),
    "chests/dungeon_vault_abyss_echo": vault_table(
        rolls(1, relic("netherite_shovel", "Grabesstille", 2, efficiency=6, silk_touch=1, unbreaking=3, mending=1),
              relic("netherite_leggings", "Echoschritt", 2, protection=5, swift_sneak=4, unbreaking=3, mending=1),
              relic("crossbow", "Nachhall", 3, piercing=5, quick_charge=4, unbreaking=3, mending=1)), *WING_LOOT),
    "chests/dungeon_vault_abyss_throne": vault_table(
        rolls(1, relic("trident", "Zorn der Tiefe", 3, impaling=7, riptide=4, unbreaking=4, mending=1),
              relic("netherite_chestplate", "Herz des Abgrunds", 3, protection=6, unbreaking=4, mending=1),
              relic("netherite_boots", "Strömungsläufer", 3, protection=6, depth_strider=4, feather_falling=5, unbreaking=4, mending=1),
              relic("mace", "Ankerschlag", 2, density=6, breach=4, unbreaking=4, mending=1)),
        *THRONE_LOOT),
}
for d in KINDS.values():
    LOOT[f"chests/dungeon_vault_{d.id}{'_throne' if d.wings else ''}"]["pools"] += set_pools(d.tier)


# ---------------------------------------------------------------- world generation files

def processors(*rules):
    return {"processors": [{"processor_type": "minecraft:rule", "rules": [{
        "input_predicate": {"predicate_type": "minecraft:random_block_match", "block": f"minecraft:{block}", "probability": chance},
        "location_predicate": {"predicate_type": "minecraft:always_true"}, "output_state": f"minecraft:{out}"}
        for block, chance, out in rules]}]}


PROCESSORS = {
    "weathered": processors(("cobblestone", 0.25, "mossy_cobblestone"), ("stone_bricks", 0.2, "mossy_stone_bricks"),
                            ("stone_bricks", 0.25, "cracked_stone_bricks"), ("mossy_stone_bricks", 0.2, "stone_bricks"),
                            ("mossy_cobblestone", 0.2, "cobblestone")),
    "dry": processors(("cut_sandstone", 0.25, "sandstone"), ("cobblestone", 0.2, "granite"), ("mud_bricks", 0.2, "packed_mud")),
    "dungeon_easy": processors(("stone_bricks", 0.2, "cracked_stone_bricks"), ("stone_bricks", 0.2, "mossy_stone_bricks"),
                               ("cobblestone", 0.3, "mossy_cobblestone")),
    "dungeon_hard": processors(("deepslate_bricks", 0.2, "cracked_deepslate_bricks"), ("deepslate_bricks", 0.03, "gilded_blackstone"),
                               ("polished_blackstone_bricks", 0.2, "cracked_polished_blackstone_bricks")),
    "dungeon_tomb": processors(("cut_sandstone", 0.3, "sandstone"), ("smooth_sandstone", 0.1, "sandstone")),
    "dungeon_bog": processors(("mud_bricks", 0.15, "packed_mud"), ("mossy_cobblestone", 0.3, "moss_block")),
    "dungeon_frost": processors(("tuff_bricks", 0.12, "snow_block"), ("packed_ice", 0.1, "blue_ice")),
    "dungeon_mine": processors(("cobblestone", 0.25, "mossy_cobblestone"), ("stone", 0.05, "coal_ore")),
    "dungeon_cellar": processors(("bricks", 0.12, "granite"), ("cobblestone", 0.3, "mossy_cobblestone")),
    "dungeon_nest": processors(("mossy_cobblestone", 0.2, "moss_block"), ("rooted_dirt", 0.2, "coarse_dirt")),
    "dungeon_copper": processors(("waxed_cut_copper", 0.2, "waxed_exposed_cut_copper"), ("waxed_cut_copper", 0.06, "waxed_weathered_cut_copper")),
    "dungeon_cult": processors(("red_nether_bricks", 0.2, "nether_bricks"), ("nether_bricks", 0.2, "cracked_nether_bricks")),
    "dungeon_forge": processors(("deepslate_tiles", 0.2, "cracked_deepslate_tiles"), ("smooth_basalt", 0.1, "magma_block")),
    "dungeon_void": processors(("end_stone_bricks", 0.15, "end_stone"), ("obsidian", 0.1, "crying_obsidian")),
    "dungeon_abyss": processors(("prismarine_bricks", 0.2, "prismarine"), ("dark_prismarine", 0.06, "sculk")),
    "dungeon_nightmare": processors(("polished_blackstone_bricks", 0.2, "cracked_polished_blackstone_bricks"),
                                    ("polished_blackstone_bricks", 0.02, "gilded_blackstone")),
}
REGIONS = {  # palette of the ruins: biomes
    "oak": ["plains", "sunflower_plains", "meadow", "forest", "flower_forest", "birch_forest", "old_growth_birch_forest",
            "cherry_grove", "dappled_forest", "windswept_hills", "windswept_forest"],
    "spruce": ["#is_taiga", "snowy_plains", "grove"],
    "acacia": ["#is_savanna", "#is_badlands"],
    "sand": ["desert"],
    "moss": ["#is_jungle", "swamp", "mangrove_swamp", "dark_forest", "pale_garden"],
}
# No windswept biomes and mountain slopes: the ground falls too far there, see SURFACE
DUNGEON_BIOMES = ["plains", "sunflower_plains", "meadow", "#is_forest", "#is_taiga", "savanna", "savanna_plateau", "#is_badlands", "#is_jungle",
                  "desert", "snowy_plains", "swamp"]

THEME_BIOMES = {"tomb": ["desert", "#is_badlands"], "bog": ["swamp", "mangrove_swamp", "#is_jungle"],
                "frost": ["snowy_plains", "ice_spikes", "snowy_taiga"],
                "nest": ["#is_forest", "#is_taiga", "#is_jungle"], "cult": ["dark_forest", "pale_garden", "#is_taiga", "savanna", "savanna_plateau"]}
DUNGEON_WEIGHTS = {"easy": 3, "mine": 3, "cellar": 3, "copper": 3, "hard": 2, "forge": 2, "tomb": 6, "bog": 6, "frost": 6, "nest": 4, "cult": 4}


def biome_tag(biomes):
    return {"values": [f"#minecraft:{b[1:]}" if b[0] == "#" else f"minecraft:{b}" for b in biomes]}


def element(location, processor, weight=1):
    return {"element": {"element_type": "minecraft:single_pool_element", "location": location, "processors": processor,
                        "projection": "rigid"}, "weight": weight}


def pool(elements, fallback="minecraft:empty"):
    return {"elements": elements, "fallback": fallback}


def structure(biomes, start, height, adaptation, size=1, **extra):
    return {"type": "minecraft:jigsaw", "biomes": f"#{NS}:has_structure/{biomes}", "start_pool": f"{NS}:{start}", "size": size,
            "start_height": {"absolute": height}, "project_start_to_heightmap": "WORLD_SURFACE_WG", "max_distance_from_center": 80,
            "spawn_overrides": {}, "step": "surface_structures", "terrain_adaptation": adaptation, "use_expansion_hack": False, **extra}


def structure_set(structures, spacing, separation, salt):
    return {"structures": [{"structure": f"{NS}:{s}", "weight": w} for s, w in structures],
            "placement": {"type": "minecraft:random_spread", "spacing": spacing, "separation": separation, "salt": salt,
                          "exclusion_zone": {"other_set": "minecraft:villages", "chunk_count": 6}}}


def build(jar):
    """All files of the pack: path below data/ -> dict (JSON) or Template."""
    with zipfile.ZipFile(jar) as outer:
        inner = next(n for n in outer.namelist() if re.fullmatch(r"META-INF/versions/.*\.jar", n))
        game = zipfile.ZipFile(io.BytesIO(outer.read(inner)))
    version = json.loads(game.read("version.json"))["world_version"]
    files = {}
    own, tags = f"{NS}/worldgen/", f"{NS}/tags/worldgen/biome/has_structure/"

    # Small ruins
    ruins = []
    for i, (region, biomes) in enumerate(REGIONS.items()):
        proc = f"{NS}:{'dry' if region in ('acacia', 'sand') else 'weathered'}"
        files[f"{tags}ruin_{region}.json"] = biome_tag(biomes)
        for kind, make, height, adaptation, weight in (
                ("watchtower", watchtower, 0, "beard_thin", 3), ("farmhouse", farmhouse, 0, "beard_thin", 3), ("well", well, -WELL_G, "none", 2)):
            sid = f"{kind}_{region}"
            for v in (1, 2):
                files[f"{NS}/structure/ruins/{sid}_{v}.nbt"] = make(region, 100 * v + i)
            files[f"{own}template_pool/ruins/{sid}.json"] = pool([element(f"{NS}:ruins/{sid}_{v}", proc) for v in (1, 2)])
            files[f"{own}structure/{sid}.json"] = structure(f"ruin_{region}", f"ruins/{sid}", height, adaptation)
            ruins.append((sid, weight))
    files[f"{own}structure_set/ruins.json"] = structure_set(ruins, RUIN_SPACING, 10, 712004311)

    # Dungeons
    files[f"{tags}dungeon.json"] = biome_tag(DUNGEON_BIOMES)
    for d in KINDS.values():
        for name, templates in dungeon_parts(d).items():
            for i, t in enumerate(templates, 1):
                files[f"{NS}/structure/dungeon/{d.id}/{name}_{i}.nbt"] = t
            files[f"{own}template_pool/dungeon/{d.id}/{name}.json"] = pool(
                [element(f"{d.pool}{name}_{i}", f"{NS}:dungeon_{d.id}") for i in range(1, len(templates) + 1)],
                "minecraft:empty" if name in ("cap", "entrance", "top") else f"{d.pool}cap")
        biomes = "dungeon"
        if d.id in THEME_BIOMES:
            biomes = f"dungeon_{d.id}"
            files[f"{tags}{biomes}.json"] = biome_tag(THEME_BIOMES[d.id])
        files[f"{own}structure/dungeon_{d.id}.json"] = structure(
            biomes, f"dungeon/{d.id}/entrance", -d.depth, "encapsulate", 7, liquid_settings="ignore_waterlogging")
        files[f"{own}structure/dungeon_{d.id}_top.json"] = structure(
            biomes, f"dungeon/{d.id}/top", -d.depth, "none", liquid_settings="ignore_waterlogging")
    # The two sets must stay equal (order, weights, spacing, salt): then the game picks the same chunk, kind and rotation
    for end in ("", "_top"):
        files[f"{own}structure_set/dungeons{end}.json"] = structure_set(
            [(f"dungeon_{k}{end}", w) for k, w in DUNGEON_WEIGHTS.items()], DUNGEON_SPACING, 24, 712004312)
        files[f"{own}structure_set/dungeon_nightmare{end}.json"] = structure_set(
            [(f"dungeon_{d.id}{end}", 1) for d in KINDS.values() if d.wings], NIGHTMARE_SPACING, 40, 712004313)
    # For /locate structure #structures:dungeon
    tag_dir = f"{NS}/tags/worldgen/structure/"
    files[f"{tag_dir}dungeon.json"] = {"values": [f"{NS}:dungeon_{k}" for k in KINDS]}
    for tier, name in TIERS.items():
        files[f"{tag_dir}dungeons_{name}.json"] = {"values": [f"{NS}:dungeon_{d.id}" for d in KINDS.values() if d.tier == tier]}
    files[f"{tag_dir}ruins.json"] = {"values": [f"{NS}:{sid}" for sid, _ in ruins]}
    for name, config in TRIALS.items():
        files[f"{NS}/trial_spawner/{name}.json"] = config
    # Slow digging in every dungeon, and a curse on whoever comes without the armour for it. The game itself checks the
    # trigger once a second per player, only the function runs for players who are inside.
    def this(**predicate):
        return {"type": "minecraft:entity_properties", "entity": "this", "predicate": {f"minecraft:{k}": v for k, v in predicate.items()}}

    files[f"{NS}/advancement/dungeon/inside.json"] = {
        "criteria": {"inside": {"trigger": "minecraft:location", "conditions": {"player":
            this(location={"structures": f"#{NS}:dungeon", "can_see_sky": False})}}},
        "rewards": {"function": f"{NS}:dungeon/inside"}}
    lines = [
        "# As a player in a dungeon, once a second: slow digging, and the curse without the right armour",
        f"advancement revoke @s only {NS}:dungeon/inside",
        "# Dungeons from before the bedrock shell: their reinforced deepslate can be mined from outside",
        "execute at @s run fill ~-20 ~-4 ~-20 ~20 ~14 ~20 minecraft:bedrock replace minecraft:reinforced_deepslate",
        "execute if entity @s[gamemode=creative] run return 0",
        "execute if entity @s[gamemode=spectator] run return 0"]
    for tier, (materials, enchanted, text) in ARMOR.items():
        name = TIERS[tier]
        files[f"{NS}/predicate/dungeon/in_{name}.json"] = this(location={"structures": f"#{NS}:dungeons_{name}"})
        worn = {slot: {"items": [f"minecraft:{m}_{piece}" for m in materials],
                       **({"predicates": {"minecraft:enchantments": [{"levels": {"min": 1}}]}} if enchanted else {})}
                for piece, slot in PIECES.items()}
        # One piece may be missing: it can break in the middle of a fight
        files[f"{NS}/predicate/dungeon/ready_{name}.json"] = {"type": "minecraft:any_of", "terms": [
            this(equipment={k: v for k, v in worn.items() if k != missing}) for missing in worn]}
        lines.append(f"execute if predicate {NS}:dungeon/in_{name} unless predicate {NS}:dungeon/ready_{name} "
                     f"run function {NS}:dungeon/curse {{armor:\"{text}\"}}")
    lines += ["# Mining fatigue also slows attacks by 10 % per level. Haste gives that back and hardly helps the digging",
              f"execute if predicate {NS}:dungeon/in_hardcore run effect give @s minecraft:haste 6 3 true",
              f"execute if predicate {NS}:dungeon/in_hardcore run return run effect give @s minecraft:mining_fatigue 6 2 true",
              "effect give @s minecraft:haste 6 2 true",
              "effect give @s minecraft:mining_fatigue 6 1 true"]
    files[f"{NS}/function/dungeon/inside.mcfunction"] = "\n".join(lines) + "\n"
    files[f"{NS}/function/dungeon/curse.mcfunction"] = (
        "# As a player without the armour the dungeon asks for: half a heart a second, past armour, until they leave\n"
        '$title @s actionbar {"text":"Fluch des Dungeons! Hier brauchst du: $(armor)","color":"red"}\n'
        "effect give @s minecraft:slowness 3 1 true\n"
        "effect give @s minecraft:weakness 3 1 true\n"
        "damage @s 1 minecraft:magic\n")

    for name, content in LOOT.items():
        files[f"{NS}/loot_table/{name}.json"] = content
    for name, content in PROCESSORS.items():
        files[f"{own}processor_list/{name}.json"] = content

    # Villages: the vanilla pools with our parts at the end
    for i, (biome, (_, proc, _, _)) in enumerate(VILLAGE.items()):
        files[f"{NS}/structure/village/{biome}/stall.nbt"] = stall(biome, 60 + i)
        files[f"{NS}/structure/village/{biome}/garden.nbt"] = garden(biome, 70 + i)
        for name, make in (("bell_tower", bell_tower), ("market_hall", market_hall), ("chicken_yard", chicken_yard),
                           ("stable", stable), ("greenhouse", greenhouse), ("apiary", apiary)):
            files[f"{NS}/structure/village/{biome}/{name}.nbt"] = make(biome, 80 + i)
        for kind in DECOR:
            files[f"{NS}/structure/village/{biome}/{kind}.nbt"] = decor(biome, kind, 90 + i)
        for zombie in (False, True):
            path = f"minecraft/worldgen/template_pool/village/{biome}/{'zombie/' if zombie else ''}houses.json"
            files[path] = json.loads(game.read("data/" + path))
            suffix = "_zombie" if zombie else ""
            for name, make in HOUSES:
                files[f"{NS}/structure/village/{biome}/{name}{suffix}.nbt"] = make(biome, zombie, 50 + i)
            proc_id = f"minecraft:zombie_{biome}" if zombie else proc
            # The big houses often find no room, so they get more weight. Measured over 934 villages: windmill, stable and
            # apiary each stand in 41-45 % of them; still more weight mostly repeats them and crowds out the homes.
            files[path]["elements"] += [element(f"{NS}:village/{biome}/{name}", proc_id, weight) for name, weight in (
                (f"cottage{suffix}", 6), (f"cottage_2{suffix}", 6), (f"townhouse{suffix}", 6), (f"townhouse_2{suffix}", 6),
                (f"bakery{suffix}", 6), (f"windmill{suffix}", 35), (f"tavern{suffix}", 7), (f"tavern_2{suffix}", 7), ("stable", 30),
                ("market_hall", 12), ("greenhouse", 10), ("bell_tower", 3), ("chicken_yard", 3), ("apiary", 12), ("stall", 2), ("garden", 2))]
            path = path.replace("houses.json", "decor.json")
            files[path] = json.loads(game.read("data/" + path))
            share = max(1, round(sum(e["weight"] for e in files[path]["elements"]) / 12))
            files[path]["elements"] += [element(f"{NS}:village/{biome}/{kind}", proc_id, share) for kind in DECOR]
    return files, version, game


def check(files, game):
    """Everything a file points to must exist, else the server does not start or a building stays away."""
    names = set(game.namelist())

    def exists(kind, ref, ext=".json"):
        ns, path = ref.split(":")
        return f"{ns}/{kind}/{path}{ext}" in files or f"data/{ns}/{kind}/{path}{ext}" in names

    blocks = {n.split("/")[-1][:-5] for n in names if n.startswith("data/minecraft/loot_table/blocks/")}
    blocks |= {"air", "jigsaw", "water", "soul_fire", "spawner", "bedrock", "suspicious_sand", "suspicious_gravel", "bubble_column", "fire", "cake", "powder_snow", "lava"}  # have no loot table
    for path, f in files.items():
        if "/trial_spawner/" in path:
            tables = [e["data"] for e in f["loot_tables_to_eject"]]
            tables += [e["data"]["equipment"]["loot_table"] for e in f["spawn_potentials"] if "equipment" in e["data"]]
            assert all(exists("loot_table", x) for x in tables), (path, tables)
        if isinstance(f, Template):
            for (x, _, z), (name, props, _) in f.b.items():
                if name == "jigsaw" and props["orientation"] not in ("up_north", "down_south"):
                    assert x in (0, f.size[0] - 1) or z in (0, f.size[2] - 1), (path, "connector not at the edge", x, z)
            for name, _, nbt in f.b.values():
                assert name in blocks or name.replace("wall_", "") in blocks, (path, name)
                nbt = nbt or {}
                assert "ominous_config" not in nbt or exists("trial_spawner", nbt["ominous_config"]), (path, nbt)
                assert name != "vault" or exists("loot_table", nbt["config"]["loot_table"]), (path, nbt)
                assert "LootTable" not in nbt or exists("loot_table", nbt["LootTable"]), (path, nbt)
                if nbt.get("pool", "minecraft:empty") != "minecraft:empty":
                    assert exists("worldgen/template_pool", nbt["pool"]), (path, nbt)
        elif "/template_pool/" in path:
            for e in (e["element"] for e in f["elements"]):
                if "location" in e:
                    assert exists("structure", e["location"], ".nbt"), (path, e)
                if isinstance(e.get("processors"), str):
                    assert exists("worldgen/processor_list", e["processors"]), (path, e)


def pack_of(path):
    """Which of the three packs a file belongs to. All share the namespace, so ids in existing worlds stay valid."""
    if "village" in path:
        return "villages"
    return "dungeons" if re.search(r"dungeon|treasure|equipment/", path) else "structures"


def main():
    root, jar = Path(sys.argv[1]), sys.argv[2]
    files, version, game = build(jar)
    packs = {name: {} for name in ("structures", "dungeons", "villages")}
    for path, f in files.items():
        packs[pack_of(path)][path] = f
    for name, own in packs.items():
        check(own, game)  # each pack must work without the others
    for name, own in packs.items():
        shutil.rmtree(root / name / "data", ignore_errors=True)
        for path, f in own.items():
            out = root / name / "data" / path
            out.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(f, Template):
                out.write_bytes(gzip.compress(b"\x0a\0\0" + f.nbt(version), mtime=0))
            else:
                out.write_text(f if isinstance(f, str) else json.dumps(f, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(name, len(own), "files")
    print("data version", version)


if __name__ == "__main__":
    main()
