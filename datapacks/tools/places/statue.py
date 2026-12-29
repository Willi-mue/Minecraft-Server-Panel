"""Colossal stone knight, sunk into the ground to the hips (1) or to the chest (2); a treasure chamber sits in its helm."""
import math
from types import SimpleNamespace

from gen_structures import Template, item, table, vines

PLACE = {
    "biomes": ["plains", "meadow", "sunflower_plains", "savanna"],
    "ground": 12,
    "adaptation": "none",
    "spacing": 60,
    "separation": 20,
    "variants": 2,
    "rules": [("cobblestone", 0.25, "mossy_cobblestone"), ("stone_bricks", 0.2, "mossy_stone_bricks")],
    "loot": {
        "chests/statue_treasure": table("chest", ((4, 6), [
            item("diamond", 5, 1, 2), item("gold_ingot", 10, 2, 6), item("emerald", 8, 2, 5), item("ender_pearl", 5, 1, 2),
            item("golden_apple", 4), item("experience_bottle", 6, 2, 5)]),
            (1, [item("diamond_pickaxe", 2, enchant=True), item("iron_sword", 3, enchant=True),
                 item("iron_axe", 2, enchant=True)])),
        "chests/statue_supplies": table("chest", ((3, 5), [
            item("bread", 12, 1, 4), item("arrow", 10, 4, 12), item("iron_nugget", 8, 3, 9), item("coal", 10, 2, 6),
            item("string", 6, 1, 4), item("leather", 6, 1, 3)])),
    },
    "soil": "grass_block",
    "look": "plains",
}

G = 12                 # grass layer: the hips stand on it
CX, CZ = 24.0, 20.5    # axis of the body; cell x is centred on x + 0.5, so the body is symmetric about x = 24
FRONT = 24             # last cell of the front face (the front faces south, z grows south)
W, H, D = 48, 48, 36

MATS = {
    False: dict(plate="smooth_stone", plate2="polished_andesite", brick="stone_bricks", joint="deepslate_tiles",
                trim="chiseled_stone_bricks", recess="polished_blackstone", copper="waxed_oxidized_cut_copper",
                mid="polished_diorite", edge="smooth_stone", cloth="deepslate_tiles", cloth2="polished_deepslate",
                stone="cobblestone", stair="stone_brick_stairs"),
    True: dict(plate="stone_bricks", plate2="mossy_stone_bricks", brick="mossy_cobblestone", joint="deepslate_tiles",
               trim="chiseled_stone_bricks", recess="polished_blackstone", copper="waxed_oxidized_cut_copper",
               mid="polished_diorite", edge="smooth_stone", cloth="deepslate_tiles", cloth2="polished_deepslate",
               stone="mossy_cobblestone", stair="stone_brick_stairs"),
}


def ball(c, r, e=2):
    """Superellipsoid: e = 2 an ellipsoid, 3 a rounded barrel."""
    return lambda x, y, z: sum(abs((p - q) / s) ** e for p, q, s in zip((x, y, z), c, r)) <= 1


def capsule(a, b, ra, rb=None):
    """Tapered tube from a to b: arms, legs."""
    rb = ra if rb is None else rb
    d = [q - p for p, q in zip(a, b)]
    n = sum(e * e for e in d)

    def inside(x, y, z):
        k = min(1, max(0, sum((p - q) * e for p, q, e in zip((x, y, z), a, d)) / n))
        return math.dist((x, y, z), [p + e * k for p, e in zip(a, d)]) <= ra + (rb - ra) * k
    return inside


def profile(points, e=2.5):
    """Body along y: (y, half width, half depth) pairs, interpolated; the V of the waist comes from the points."""
    def inside(x, y, z):
        for (ya, xa, za), (yb, xb, zb) in zip(points, points[1:]):
            if ya <= y <= yb:
                k = (y - ya) / (yb - ya)
                rx, rz = xa + (xb - xa) * k, za + (zb - za) * k
                return abs((x - CX) / rx) ** e + abs((z - CZ) / rz) ** e <= 1
        return False
    return inside


def box(x0, x1, y0, y1, z0, z1):
    """Inclusive cell ranges, tested on the cell centre."""
    return lambda x, y, z: x0 <= math.floor(x) <= x1 and y0 <= math.floor(y) <= y1 and z0 <= math.floor(z) <= z1


def mirror(f):
    return lambda x, y, z: f(2 * CX - x, y, z)


def parts():
    """(part name, shape); the first shape that holds a cell names it."""
    out = [
        ("helm", ball((CX, 39.5, CZ), (4.0, 4.7, 4.7), 3)),
        ("neck", box(22, 25, 33, 34, 18, 23)),
        ("torso", profile([(17, 5.0, 3.6), (19, 5.0, 3.5), (24, 6.6, 4.2), (28, 7.0, 4.5), (31, 6.4, 4.1), (33, 5.6, 3.7)])),
        ("hips", profile([(12, 5.6, 4.2), (17, 5.8, 4.4)])),
        ("pauldron", ball((CX - 8.0, 32.4, CZ), (3.6, 2.2, 3.8), 2)),   # three layered plates, each lower one wider
        ("pauldron", ball((CX - 8.6, 30.2, CZ), (4.0, 2.0, 4.1), 2)),
        ("pauldron", ball((CX - 9.2, 28.0, CZ), (4.2, 1.8, 4.3), 2)),
        ("arm", capsule((CX - 8.0, 30, CZ), (CX - 11.5, 20, 21.0), 2.0)),  # upper arm from the pauldron, elbow at the belt
        ("arm", capsule((CX - 11.5, 20, 21.0), (CX - 1.5, 21.5, 25.0), 2.0, 1.9)),  # forearm inward and forward
        ("legs", capsule((CX - 4, 9, CZ), (CX - 4.5, 3, CZ), 3.2, 2.8)),
        ("legs", capsule((CX + 4, 9, CZ), (CX + 4.5, 3, CZ), 3.2, 2.8)),
    ]
    out += [(n, mirror(f)) for n, f in out if n in ("pauldron", "arm", "legs")]
    out += [  # two fists on the grip, the blade planted three blocks in front of the belly
        ("fist", box(21, 23, 20, 22, 25, 27)), ("fist", box(21, 23, 23, 25, 25, 27)),
        ("fist", box(24, 26, 20, 22, 25, 27)), ("fist", box(24, 26, 23, 25, 25, 27)),
        ("blade", box(23, 25, G, 25, 27, 27)),
        ("guard", box(19, 29, 26, 26, 27, 27)),
        ("guard", box(23, 25, 27, 27, 27, 27)),                     # pommel
    ]
    return out


def part_material(V, name, x, y, z):
    """Zone material from the cell of the unsunk body: plates light, joints and recesses dark, trims in copper."""
    if name == "helm":
        if z == FRONT and y in (39, 40) and 21 <= x <= 26:
            return V["recess"]                                       # eye slit, one block deep
        if z == FRONT and (x, y) in ((21, 36), (26, 36), (21, 42), (26, 42)):
            return V["recess"]                                       # breathing holes
        if z == FRONT and x in (23, 24) and 35 <= y <= 43:
            return V["copper"]                                       # copper strip down the front
        return V["plate"]
    if name == "neck":
        return V["joint"]
    if name == "torso":
        if z == FRONT and x in (23, 24) and 19 <= y <= 30:
            return V["trim"]
        if y in (17, 18):
            return V["copper"] if (z == FRONT and x in (23, 24)) else V["joint"]
        return V["joint"] if y == 26 else V["plate"]
    if name == "pauldron":
        return V["joint"] if y == 29 else (V["plate"] if y >= 30 else V["plate2"])
    if name == "hips":
        return V["brick"]
    if name == "arm":
        return V["joint"] if 19 <= y <= 21 else V["plate2"]
    if name == "fist":
        return V["brick"]
    if name == "blade":
        return V["mid"] if x == 24 else V["edge"]
    if name == "guard":
        return V["copper"]
    return V["stone"]


def climb(t, cells, stair, facing):
    """Stairs one step higher per cell, with two cells of headroom carved above each step."""
    for x, y, z in cells:
        t.set(x, y, z, f"{stair}[facing={facing},half=bottom]")
        t.set(x, y + 1, z, "air")
        t.set(x, y + 2, z, "air")


def upright(t, V):
    """The earth around the hips; from the back at ground level a tunnel, a few stairs, then a ladder up the back."""
    for x in range(W):
        for z in range(D):
            r = math.hypot(x + .5 - CX, z + .5 - CZ)
            if r <= 7 or r <= 10 and t.free(x, G, z):
                t.set(x, G, z, "dirt" if r <= 7 else "coarse_dirt")
            if r <= 7:
                t.set(x, G + 1, z, "moss_block" if (x + z) % 3 else "podzol[snowy=false]")
    for x in range(23, 26):
        for z in range(13, 16):
            t.set(x, G + 1, z, "coarse_dirt")                        # tunnel floor
            t.box(x, G + 2, z, x, G + 4, z, "air")
    climb(t, [(24, G + 2 + i, 16 + i) for i in range(3)], V["stair"], "south")
    return G + 5


def sunken(t):
    """Churned earth around the chest, a breach in the back to the ladder."""
    for x in range(W):
        for z in range(D):
            r = math.hypot((x + .5 - CX) / 1.5, z + .5 - CZ)
            if r < 10 and t.free(x, G, z):
                t.set(x, G, z, t.rng.choice(["coarse_dirt", "moss_block", "rooted_dirt"]))
            if r < 7.5 + t.rng.random() * 1.5 and t.free(x, G + 1, z):
                t.set(x, G + 1, z, t.rng.choice(["moss_block", "coarse_dirt", "mossy_cobblestone"]))
    t.box(23, G + 1, 8, 25, G + 3, 18, "air")
    t.box(24, G + 4, 14, 24, G + 4, 17, "air")
    t.box(23, G, 10, 25, G, 18, "coarse_dirt")
    for x, y, z in ((22, G + 1, 13), (26, G + 1, 12), (26, G + 2, 13), (21, G + 1, 11)):  # what broke out
        t.set(x, G, z, "dirt")
        t.set(x, G + 1, z, "mossy_cobblestone")
        t.set(x, y, z, "mossy_cobblestone")
    return G + 1


def build(variant, seed):
    t = Template(W, H, D, seed)
    sunk = variant == 2
    V = MATS[sunk]
    down = 9 if sunk else 0  # how much deeper the knight stands
    shapes = parts()

    for x in range(W):
        for y in range(down, H):
            for z in range(D):
                name = next((n for n, f in shapes if f(x + .5, y + .5, z + .5)), None)
                if name:
                    t.set(x, y - down, z, part_material(V, name, x, y, z))

    # Crest: rises 3 above the helm and falls down the back
    crest = [(44, z) for z in range(16, 25)] + [(45, z) for z in range(19, 24)] + [(46, z) for z in range(19, 23)] + \
            [(y, z) for y in range(40, 44) for z in (14, 15)]
    for y, z in crest:
        for x in (23, 24):
            t.set(x, y - down, z, V["copper"])

    # Cape: one dark panel with fold stripes behind the body down to the grass
    for x in range(21, 28):
        for y in range(G + 1, 29 - down):
            if t.get(x, y, 15) is None:
                t.set(x, y, 15, V["cloth2"] if x in (22, 25) else V["cloth"])

    foot = sunken(t) if sunk else upright(t, V)
    for y in range(foot, 36 - down):
        t.set(24, y, 19, "ladder[facing=north,waterlogged=false]")

    # Treasure chamber in the helm, a soul lantern for a faint glow behind the eye slit
    room = 36 - down
    t.box(22, room, 18, 25, room + 2, 21, "air")
    t.set(24, room - 1, 19, "ladder[facing=north,waterlogged=false]")
    t.chest(23, room, 21, "north", "statue_treasure")
    t.set(24, room + 2, 19, "soul_lantern[hanging=true,waterlogged=false]")
    if sunk:  # the helm is broken open on the west side, a bush grows out of it
        for x in (20, 21):
            for y in range(room + 1, room + 5):
                for z in range(18, 22):
                    if t.get(x, y, z):
                        t.set(x, y, z, "air")
        for x, y, z in ((21, 0, 18), (21, 0, 19), (21, 0, 20), (21, 0, 21), (20, 0, 19), (20, 0, 20), (21, 1, 18), (20, 1, 19)):
            t.set(x, room + 1 + y, z, "azalea_leaves[persistent=true,distance=1,waterlogged=false]")

    # Boulders on a dirt base
    boulders = [(9, 12), (13, 7), (34, 10), (37, 20), (6, 28), (31, 31), (38, 30)]
    for i, (x, z) in enumerate(boulders):
        for dx in (0, 1):
            for dz in (0, 1):
                t.set(x + dx, G, z + dz, "dirt")
                t.set(x + dx, G + 1, z + dz, V["stone"] if (i + dx) % 2 else "mossy_cobblestone")
    t.set(9, G + 2, 12, "mossy_cobblestone")

    if sunk:  # moss lies on everything that looks up
        for x, y, z in list(t.b):
            if y > G + 1 and t.full(x, y, z) and t.get(x, y + 1, z) is None and t.rng.random() < 0.45:
                t.set(x, y + 1, z, "moss_carpet")
    vines(t, SimpleNamespace(moss=0.6), 0.4 if sunk else 0.15)
    for p in [p for p, cell in t.b.items() if cell[0] == "vine" and p[1] <= G]:  # none inside the earth
        del t.b[p]
    t.set(35, G, 12, "dirt")
    t.barrel(35, G + 1, 12, table="statue_supplies")
    for x in range(W):  # on a slope nothing hangs in the air
        for z in range(D):
            if t.full(x, G, z):
                for y in range(G - 1, 2, -1):
                    if t.get(x, y, z) is None:
                        t.set(x, y, z, "dirt" if y > G - 4 else t.rng.choice(["stone", "cobblestone", "dirt"]))
    return t
