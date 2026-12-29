"""Desert oasis: a clear pond with palms, striped tents and a camel rest around a campfire."""
import math

from gen_structures import Template, item, table

G = 4  # y of the ground layer: sand, grass and the pond surface one below
W, H, D = 44, 22, 44
PLACE = {"biomes": ["desert"], "ground": G, "adaptation": "none", "spacing": 30, "separation": 10, "variants": 2,
         "rules": [("sandstone", 0.1, "cut_sandstone")],
         "loot": {
             "chests/oasis_tent": table("chest", ((2, 4), [
                 item("bread", 10, 1, 3), item("cocoa_beans", 8, 1, 4), item("sugar", 8, 2, 6), item("glass_bottle", 6, 1, 3),
                 item("gold_nugget", 6, 2, 6), item("leather", 6, 1, 3), item("emerald", 4, 1, 2), item("compass", 2)])),
             "chests/oasis_trader": table("chest", ((3, 6), [
                 item("emerald", 8, 1, 3), item("wheat", 8, 4, 10), item("lead", 4, 1, 2), item("iron_nugget", 5, 2, 8),
                 item("paper", 6, 2, 6), item("map", 3), item("spyglass", 2), item("name_tag", 2), item("saddle", 1)])),
         },
         "soil": "sand", "look": "desert"}

WOOD = "jungle"
FLOWERS = ["blue_orchid", "allium", "cornflower", "azure_bluet", "poppy", "short_grass", "fern", "short_grass"]
NEIGHBOURS = ((1, 0), (-1, 0), (0, 1), (0, -1))
ALL8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))
# stair roofs need a full block and its stairs in one material; the pairs alternate as stripes
ROOF = {1: (("red_sandstone", "red_sandstone_stairs"), ("sandstone", "sandstone_stairs")),
        2: (("quartz_block", "quartz_stairs"), ("purpur_block", "purpur_stairs"))}


def outline(rng, base, amp, elong, phase):
    """Ragged but smooth outline: radius as a function of the angle, elongated along one axis."""
    waves = [(k, rng.uniform(0, amp), rng.uniform(0, 2 * math.pi)) for k in (3, 4, 6)]
    return lambda a: base * (1 + elong * math.cos(2 * (a - phase))) + sum(c * math.cos(k * a + p) for k, c, p in waves)


def stack(t, x, z, top, cap, under=None):
    """Solid column up to top; sand needs something solid under it, so the sandstone goes all the way down."""
    for y in range(top):
        t.set(x, y, z, under if under and y == top - 1 else "sandstone")
    t.set(x, top, z, cap)


def inside(t, x, z):
    return 0 <= x < t.size[0] and 0 <= z < t.size[2]


def bed_at(t, color, x, y, z):
    """Foot at (x, z), head to the north (gen_structures.bed with a height)."""
    t.set(x, y, z, f"{color}_bed[facing=north,occupied=false,part=foot]", {"id": "minecraft:bed"})
    t.set(x, y, z - 1, f"{color}_bed[facing=north,occupied=false,part=head]", {"id": "minecraft:bed"})


def aframe(t, x0, z0, n, mats, door, rug):
    """A-frame ridge tent, 7 wide and n long: a stepped roof of stairs in two stripes that run from the ridge
    down to the eaves, a wide open flap on the door end, carved room with a rug, cushions and a lantern."""
    y0, w, mid = G + 1, 7, z0 + 3
    for x in range(x0, x0 + n):
        blk, stair = mats[((x - x0) // 2) % 2]
        for r in range(3):  # wall r, then one step up and in per block, to the ridge
            for zz, face in ((z0 + r, "south"), (z0 + w - 1 - r, "north")):
                for y in range(y0, y0 + 2 + r):
                    t.set(x, y, zz, blk)
                t.set(x, y0 + 2 + r, zz, f"{stair}[facing={face},half=bottom]")
        for y in range(y0, y0 + 6):  # the ridge
            t.set(x, y, mid, blk)
    for x, end in ((x0, door == "front"), (x0 + n - 1, door != "front")):  # gable ends, the door end is open
        blk = mats[0][0]
        for zz in range(z0, z0 + w):
            for y in range(y0, y0 + 2 + min(zz - z0, z0 + w - 1 - zz)):
                t.set(x, y, zz, blk)
        if end:
            for zz in range(mid - 1, mid + 2):  # the flap, wide enough to look in
                for y in (y0, y0 + 1):
                    t.set(x, y, zz, "air")
    for x in range(x0 + 1, x0 + n - 1):  # carved room under the roof: 2 high, ceiling at y0+2
        for zz in range(z0 + 1, z0 + w - 1):
            for y in (y0, y0 + 1):
                t.set(x, y, zz, "air")
            t.set(x, y0, zz, f"{rug[1] if zz in (z0 + 1, z0 + w - 2) else rug[0]}_carpet")
    cx = x0 + n // 2
    t.lantern(cx, y0 + 1, mid, hanging=True)
    t.set(cx - 1, y0, mid - 1, f"{rug[1]}_wool")
    t.set(cx + 1, y0, mid + 1, f"{rug[1]}_wool")
    t.pot(x0 + n - 2, y0, z0 + 1, "west")
    t.set(cx, y0 + 6, mid, f"{WOOD}_fence")  # the pole tip
    t.lantern(cx, y0 + 7, mid)


def yurt(t, cx, cz, cols, door, rug):
    """Round tent: wall ring of stripes running up from the ground, a stepped cone roof, a door gap, rug inside."""
    y0, R = G + 1, 3.2
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            d = math.hypot(x - cx, z - cz)
            if d > R:
                continue
            sector = int((math.atan2(z - cz, x - cx) + math.pi) / (math.pi / 4)) % 2  # 8 radial stripes
            m = f"{cols[sector]}_wool"
            if d > R - 1.1:  # walls, with the door gap
                if (x - cx) * door[0] + (z - cz) * door[1] > 0.7 * d and d > R - 1.6:
                    continue
                for y in (y0, y0 + 1):
                    t.set(x, y, z, m)
    for j, rad in enumerate((R, R - 1.4, 1.0)):  # roof layers, each one smaller and one higher
        for x in range(cx - 4, cx + 5):
            for z in range(cz - 4, cz + 5):
                d = math.hypot(x - cx, z - cz)
                if d <= rad:
                    sector = int((math.atan2(z - cz, x - cx) + math.pi) / (math.pi / 4)) % 2
                    t.set(x, y0 + 2 + j, z, f"{cols[sector]}_wool")
    for x in range(cx - 2, cx + 3):
        for z in range(cz - 2, cz + 3):
            if math.hypot(x - cx, z - cz) < R - 1.1:
                for y in (y0, y0 + 1):
                    t.set(x, y, z, "air")
                t.set(x, y0, z, f"{rug[0]}_carpet")
    t.lantern(cx, y0 + 1, cz, hanging=True)
    t.set(cx, y0 + 5, cz, f"{WOOD}_fence")
    t.lantern(cx, y0 + 6, cz)


def pavilion(t, x0, z0, cols, bed, door):
    """Open pavilion 11 by 9: curtained back and sides with a door, a sweeping roof (steep in the middle, flat at the
    eaves, scalloped carpet edge), fence corner poles, and a furnished room visible from the open front."""
    y0, WX, WZ = G + 1, 11, 9
    for x in range(x0, x0 + WX):
        for z in range(z0, z0 + WZ):
            u = max(abs(x - x0 - 5) / 5.5, abs(z - z0 - 4) / 4.5)
            h = 2 if u < 0.35 else 1 if u < 0.7 else 0
            for y in range(y0 + 3, y0 + 4 + h):
                t.set(x, y, z, f"{cols[((x - x0) // 2) % 2]}_wool")  # stripes run from the peak to the eaves
            if h == 0 and u > 0.85 and (x + z) % 2:
                t.set(x, y0 + 4, z, f"{cols[1]}_carpet")
    for x in range(x0, x0 + WX):  # back wall
        for y in (y0, y0 + 1):
            t.set(x, y, z0 + WZ - 1, f"{cols[(x - x0) // 2 % 2]}_wool")
    for z in range(z0, z0 + WZ - 1):  # sides, with the door on one of them
        for side in (x0, x0 + WX - 1):
            for y in (y0, y0 + 1):
                t.set(side, y, z, f"{cols[(z - z0) // 2 % 2]}_wool")
    dx = x0 if door < 0 else x0 + WX - 1
    for z in (z0 + 3, z0 + 4):
        for y in (y0, y0 + 1):
            t.set(dx, y, z, "air")
    for x, z in ((x0, z0), (x0 + WX - 1, z0), (x0, z0 + WZ - 1), (x0 + WX - 1, z0 + WZ - 1)):
        t.box(x, y0, z, x, y0 + 2, z, f"{WOOD}_fence")
    for x in range(x0 + 1, x0 + WX - 1):  # the room: 3 high under the roof
        for z in range(z0 + 1, z0 + WZ - 1):
            for y in range(y0, y0 + 3):
                t.set(x, y, z, "air")
            t.set(x, y0, z, f"{cols[1]}_carpet" if (x + z) % 3 else f"{cols[0]}_carpet")
    t.set(x0 + 4, y0, z0 + 4, f"{WOOD}_slab[type=bottom]")  # low table with cushions round it
    for x, z in ((x0 + 3, z0 + 4), (x0 + 5, z0 + 4), (x0 + 4, z0 + 3), (x0 + 4, z0 + 5)):
        t.set(x, y0, z, f"{cols[0]}_wool")
    bed_at(t, bed, x0 + WX - 3, y0, z0 + 3)
    t.chest(x0 + 2, y0, z0 + 6, "east" if door < 0 else "west", "oasis_tent")
    t.pot(x0 + 1, y0, z0 + 1, "east")
    t.lantern(x0 + 2, y0 + 2, z0 + 2, hanging=True)
    t.lantern(x0 + 7, y0 + 2, z0 + 6, hanging=True)


def rest(t, x0, z0, cols):
    """Camel rest on packed mud: a sagging shade sail on four corner poles, a sandstone trough with water,
    hay bales, pack barrels and a hitching post."""
    y0 = G + 1
    for x, z in ((x0, z0), (x0 + 8, z0), (x0, z0 + 6), (x0 + 8, z0 + 6)):
        t.box(x, y0, z, x, y0 + 3, z, f"{WOOD}_fence")
    for x in range(x0, x0 + 9):
        for z in range(z0, z0 + 7):
            sag = 1 if 2 <= x - x0 <= 6 and 2 <= z - z0 <= 4 else 0  # the middle of the sail sags
            t.set(x, y0 + 4 - sag, z, f"{cols[((x - x0) // 2) % 2]}_wool")
    for x in range(x0 + 5, x0 + 9):  # trough: sandstone tub, water inside the rim
        for z in range(z0 + 1, z0 + 4):
            t.set(x, y0, z, "smooth_sandstone")
            if x in (x0 + 5, x0 + 8) or z in (z0 + 1, z0 + 3):
                t.set(x, y0 + 1, z, "smooth_sandstone")
            else:
                t.set(x, y0 + 1, z, "water[level=0]")
    t.set(x0 + 1, y0, z0 + 1, "hay_block[axis=y]")
    t.set(x0 + 1, y0, z0 + 2, "hay_block[axis=y]")
    t.set(x0 + 1, y0 + 1, z0 + 1, "hay_block[axis=y]")
    for x in (x0 + 2, x0 + 3):  # pack goods beside the camels
        t.barrel(x, y0, z0 + 5, "up")
    t.set(x0 + 4, y0, z0 + 5, "hay_block[axis=y]")
    t.set(x0 + 4, y0, z0 + 6, f"{WOOD}_fence")
    t.entity(x0 + 2, y0, z0 + 2, "camel")
    t.entity(x0 + 3, y0, z0 + 3, "camel")


def fire(t, x, z):
    """Campfire in the middle of the camp with four sandstone seats facing it."""
    y0 = G + 1
    t.set(x, y0, z, "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    for (sx, sz), f in (((x - 2, z), "west"), ((x + 2, z), "east"), ((x, z - 2), "north"), ((x, z + 2), "south")):
        t.set(sx, y0, sz, f"smooth_sandstone_stairs[facing={f}]")
    for dx, dz in ((1, 1), (-1, -1)):
        t.pot(x + dx, y0, z + dz, "north")


def stall(t, x0, z0, cols):
    """Trader's stall: four posts, a striped awning, a counter with barrels and packed goods."""
    y0 = G + 1
    for x, z in ((x0, z0), (x0 + 4, z0), (x0, z0 + 4), (x0 + 4, z0 + 4)):
        t.box(x, y0, z, x, y0 + 2, z, f"stripped_{WOOD}_log[axis=y]")
    for x in range(x0, x0 + 5):
        for z in range(z0, z0 + 5):
            t.set(x, y0 + 3, z, f"{cols[((x - x0) // 2) % 2]}_wool")
    t.box(x0 + 1, y0, z0 + 1, x0 + 3, y0, z0 + 1, "smooth_sandstone")
    t.barrel(x0 + 1, y0 + 1, z0 + 1, "up")
    t.barrel(x0 + 2, y0 + 1, z0 + 1, "up", table="oasis_trader")
    t.barrel(x0 + 3, y0 + 1, z0 + 1, "up")
    t.set(x0 + 1, y0, z0 + 3, "hay_block[axis=y]")
    t.set(x0 + 2, y0, z0 + 3, "melon")
    t.set(x0 + 3, y0, z0 + 3, "melon")
    t.lantern(x0 + 2, y0 + 2, z0 + 2, hanging=True)


def palm(t, x, z, h, lean, bend, rng):
    """Slim curved trunk (one sideways step every few blocks), eight fronds that rise, arch and droop, a dense crown,
    cocoa pods as dates on the trunk. A young palm has short fronds."""
    base = G + 1
    trunk = {}
    for i in range(h):
        off = round(bend * (i / h) ** 2)
        p = (x + lean[0] * off, z + lean[1] * off)
        trunk[base + i] = p
        t.set(p[0], base + i, p[1], f"{WOOD}_wood[axis=y]")
        below = trunk.get(base + i - 1)
        if below and below != p:  # the sideways step is joined by a log under it
            t.set(p[0], base + i - 1, p[1], f"{WOOD}_wood[axis={'x' if lean[0] else 'z'}]")
    px, pz = trunk[base + h - 1]
    top = base + h
    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):  # dense core, no leaf column above it
        t.set(px + dx, top, pz + dz, "acacia_leaves")
    for dx, dz in ALL8:
        profile = (1, 1, 0, -1, -2) if h >= 7 else (1, 0, -1)
        for s, dy in enumerate(profile, 1):
            if not inside(t, px + dx * s, pz + dz * s):
                break
            for y in {dy, profile[max(0, s - 2)]}:  # where the frond drops, a second leaf joins it
                t.set(px + dx * s, top + y, pz + dz * s, "acacia_leaves" if s >= 3 else "jungle_leaves")
    for y in (top - 2, top - 3):  # dates hang on the side of the trunk
        p = trunk.get(y)
        if p and t.free(p[0] + 1, y, p[1]) and rng.random() < 0.8:
            t.set(p[0] + 1, y, p[1], "cocoa[age=2,facing=west]")


def build(variant, seed):
    t = Template(W, H, D, seed)
    rng = t.rng
    flip = variant == 2  # the second variant mirrors the layout, with another pond, tents and colours

    def at(x, z):
        return (W - x if flip else x), z

    def ox(x0, w):  # origin of a footprint of width w that starts at x0 in layout 1
        return W - x0 - w if flip else x0

    # Layout 1 (variant 2 is mirrored): pond in the middle, palms around it, the camp to the south-east
    px, pz = at(15, 15)
    pond = outline(rng, 6.8, 0.5, 0.25, 0.0 if not flip else math.pi / 2)
    beach = math.pi / 4 if not flip else 3 * math.pi / 4
    palms = [(6, 9, 9, (1, 0), 3), (10, 5, 11, (0, 1), 3), (17, 3, 8, (-1, 0), 2), (24, 5, 10, (1, 0), 3),
             (28, 10, 4, (0, 1), 1), (3, 19, 7, (1, 0), 2)]
    palms = [(*at(x, z), h, ((-lean[0], lean[1]) if flip else lean), bend) for x, z, h, lean, bend in palms]
    rest_x, rest_z = ox(30, 9), 11
    pav_x, pav_z = ox(26, 11), 27
    pav_side = 1 if flip else -1
    af_x, af_z = ox(10, 7), 33
    af_door = "back" if flip else "front"
    yurt_c = at(21, 37)
    fire_c = at(21, 29)
    stall_x, stall_z = at(27, 41)[0] - 2, 39
    # Used area: buildings, pond, palms and paths. Foundation only under and around these.
    core = set()
    for x in range(W):
        for z in range(D):
            if math.hypot(x - px, z - pz) / pond(math.atan2(z - pz, x - px)) < 1.6:
                core.add((x, z))
    boxes = [(rest_x, rest_z, 9, 7), (pav_x, pav_z, 11, 9), (af_x, af_z, 7, 7), (stall_x, stall_z, 5, 5)]
    for x0, z0, w, d in boxes:
        core |= {(x, z) for x in range(x0, x0 + w) for z in range(z0, z0 + d)}
    for cx, cz, r in [yurt_c + (4,), fire_c + (2,)] + [(x, z, 1.5) for x, z, *_ in palms]:
        core |= {(x, z) for x in range(cx - 5, cx + 6) for z in range(cz - 5, cz + 6) if math.hypot(x - cx, z - cz) <= r}
    paths = [[at(22, 17), at(22, 25), fire_c],
             [fire_c, (pav_x + (-1 if pav_side < 0 else 12), pav_z + 4)],
             [fire_c, (af_x + (-1 if af_door == "front" else 7), af_z + 3)],
             [at(31, 26), at(31, 18)]]
    path_cells = set()
    for line in paths:
        for (ax, az), (bx, bz) in zip(line, line[1:]):
            for i in range(int(max(abs(bx - ax), abs(bz - az)) * 2) + 1):
                u = i / max(1, int(max(abs(bx - ax), abs(bz - az)) * 2))
                cx, cz = round(ax + (bx - ax) * u), round(az + (bz - az) * u)
                path_cells.add((cx, cz))
    core |= path_cells
    foundation = {}
    for x in range(W):
        for z in range(D):
            best = min((math.hypot(x - a, z - b) for a in range(x - 2, x + 3) for b in range(z - 2, z + 3)
                        if (a, b) in core), default=9)
            if best <= 2.3 + rng.uniform(-0.5, 0.5):
                foundation[x, z] = best
    cover = {}
    for (x, z), best in foundation.items():
        qp = math.hypot(x - px, z - pz) / pond(math.atan2(z - pz, x - px))  # below 1: inside the pond
        grass, shore = False, False
        if qp < 1:  # clear pond: water one below the grass, bed 1 or 2 deeper
            bed = G - 3 if qp < 0.7 else G - 2
            stack(t, x, z, bed, "clay")
            for y in range(bed + 1, G):
                t.set(x, y, z, "water[level=0]")
            top = G - 1
        elif qp < 1.35:  # shore: a sand beach on the side of the camp, grass on the other side
            shore = math.cos(math.atan2(z - pz, x - px) - beach) > 0.5
            top, grass = (G - 1, False) if shore else (G, True)
        else:
            top = G
            grass = rng.random() < 0.85 * max(0, 1 - (qp - 1.35) / 2.2)
            if best > 1.2 and rng.random() < 0.35:
                top = G - 1
        if qp >= 1:
            stack(t, x, z, top, "grass_block[snowy=false]" if grass else "sand", "dirt" if grass else None)
        for y in range(top + 1, top + 4):  # clear the dune and the cover above the foundation
            if best <= 1.2:
                t.set(x, y, z, "air")
        cover[x, z] = (top, grass, shore, qp)
    for x0, z0, w, d in boxes[:1]:  # the camel rest stands on packed mud
        for x in range(x0, x0 + w):
            for z in range(z0, z0 + d):
                if (x, z) in cover:
                    stack(t, x, z, G, "packed_mud", "dirt")
    for x, z in path_cells:
        if (x, z) in cover and cover[x, z][3] >= 1:
            stack(t, x, z, G, "packed_mud", "dirt")
    # Plants: lily pads, sugar cane in clumps on the beach, flowers and grass fading into the sand
    for (x, z), (top, grass, shore, qp) in cover.items():
        if qp < 0.8 and rng.random() < 0.25:
            t.set(x, G, z, "lily_pad")
        elif shore and any(cover.get((x + dx, z + dz), (0, 0, 0, 9))[3] < 1 for dx, dz in NEIGHBOURS):
            if rng.random() < 0.6:
                t.set(x, G, z, "sugar_cane")
                if rng.random() < 0.5:
                    t.set(x, G + 1, z, "sugar_cane")
        elif qp >= 1.35 and top == G and grass and (x, z) not in path_cells and rng.random() < 0.4:
            t.set(x, G + 1, z, rng.choice(FLOWERS))
        elif qp >= 1.35 and top == G and not grass and rng.random() < 0.02:
            t.set(x, G + 1, z, "dead_bush")
    for x, z, h, lean, bend in palms:
        palm(t, x, z, h, lean, bend, rng)
    # The camp
    cols = {1: ("red", "yellow"), 2: ("cyan", "orange")}[variant]
    pavilion(t, pav_x, pav_z, cols, "red" if variant == 1 else "light_blue", pav_side)
    aframe(t, af_x, af_z, 7, ROOF[variant], af_door, ("red", "yellow") if variant == 1 else ("cyan", "white"))
    yurt(t, *yurt_c, ("orange", "white") if variant == 1 else ("purple", "yellow"), (-1, 0) if flip else (1, 0),
         ("yellow", "orange") if variant == 1 else ("cyan", "white"))
    fire(t, *fire_c)
    rest(t, rest_x, rest_z, ("white", "orange") if variant == 1 else ("light_blue", "yellow"))
    stall(t, stall_x, stall_z, ("red", "yellow") if variant == 1 else ("orange", "white"))
    # Rugs and dry plants on the sand, two cacti on bare sand without neighbours
    for (x, z), (top, grass, shore, qp) in cover.items():
        if top == G and not grass and qp >= 2.5 and (x, z) not in core and rng.random() < 0.03:
            t.set(x, G + 1, z, f"{'red' if variant == 1 else 'cyan'}_carpet")
    cacti = [(x, z) for (x, z), (top, grass, shore, qp) in cover.items() if top == G and not grass and qp >= 3
             and (x, z) not in core]
    rng.shuffle(cacti)
    placed = 0
    for x, z in cacti:
        if placed < 2 and all(t.free(x + dx, G + 1, z + dz) for dx, dz in ALL8[:4] + ((0, 0),)):
            t.set(x, G + 1, z, "cactus[age=0]")
            placed += 1
    for (x, y, z), cell in list(t.b.items()):  # the paths came after the flowers
        if cell[0] == "packed_mud" and t.get(x, y + 1, z) in (
                "cornflower", "fern", "short_grass", "poppy", "allium", "dead_bush"):
            del t.b[x, y + 1, z]
    return t
