"""Pilzhaus: a giant fly agaric in the dark forest with a spiral stair in the stem, a round room under the cap and a porch."""
import math

from gen_structures import DIRS, OPP, Template, bed, item, table

PLACE = {
    "biomes": ["dark_forest", "mushroom_fields"],
    "ground": 0,
    "adaptation": "beard_thin",
    "spacing": 28,
    "separation": 10,
    "variants": 2,
    "rules": [],  # wood and stem only age by weather in the world; nothing to swap
    "loot": {"chests/mushroom_house": table("chest", ((2, 4), [
        item("bread", 10, 1, 3), item("apple", 8, 1, 3), item("carrot", 8, 2, 4), item("baked_potato", 6, 1, 3),
        item("cookie", 6, 2, 4), item("glow_berries", 5, 2, 4), item("honey_bottle", 4, 1, 2), item("mushroom_stew", 5),
        item("bowl", 6, 1, 3), item("bone_meal", 4, 2, 6), item("golden_carrot", 2)]))},
    "soil": "podzol[snowy=false]",
    "look": "dark_forest",
}

W, C = 31, 15  # template size; the axis of the mushroom is in the middle
HALL = 2.9     # cells this close to the axis are the hall and the spiral inside the stem
FLOOR_Y = 17  # room floor: planks, with a hole where the spiral comes up
# The spiral: 16 stairs on the square ring two cells out from the axis, one block up per step.
RING = [(0, 2), (-1, 2), (-2, 2), (-2, 1), (-2, 0), (-2, -1), (-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2),
        (2, -1), (2, 0), (2, 1), (2, 2), (1, 2)]
DIR_OF = {(0, -1): "north", (0, 1): "south", (-1, 0): "west", (1, 0): "east"}
GARDEN = ["fern", "fern", "short_grass", "red_mushroom", "brown_mushroom", "short_grass"]
CHIMNEY = (-5, -3)  # offset from the axis of the chimney on the cap
VARIANTS = {
    # R: cap radius; tilt: wavy rim; base: height of the cap's underside at the rim; rise: how far it climbs
    # to the stem; rim, thick: cap thickness at the rim and extra at the middle; stem, flare: stem radius and
    # how much wider the foot is; room: room radius; small: cap of the small mushrooms; glass: the windows;
    # dots: white dots on the red cap; ring: brown rings on a flat cap instead; twin: second mushroom + bridge
    1: dict(cap="red_mushroom_block", small="brown_mushroom_block", R=10.5, tilt=0.0, base=14.0, rise=2.0,
            rim=1.5, thick=5.0, stem=3.6, flare=1.4, room=6.5, glass="yellow_stained_glass_pane", dots=11,
            ring=False, twin=False),
    2: dict(cap="brown_mushroom_block", small="red_mushroom_block", R=13.0, tilt=0.9, base=15.0, rise=0.8,
            rim=1.0, thick=4.5, stem=4.2, flare=1.8, room=9.0, glass="orange_stained_glass_pane", dots=0,
            ring=True, twin=True),
}


def d2(x, z):
    """Squared distance from the axis."""
    return (x - C) ** 2 + (z - C) ** 2


def stem_r(v, y):
    """Smooth in y: slim, swelling softly at the foot."""
    return v["stem"] + v["flare"] * math.exp(-(y - 1) / 6.0)


def mush(name, down=True):
    """Six faces: true shows the skin (cap or stem), false the pores, which show as gills on the underside."""
    faces = {f: "true" for f in ("up", "down", *DIRS)}
    faces["down"] = str(down).lower()
    return f"{name}[" + ",".join(f"{f}={s}" for f, s in faces.items()) + "]"


def cap_column(v, x, z):
    """(bottom, top, r) of the cap over this column, or None outside the cap. The rim is thin and curls
    down; the underside rises from the rim to the stem."""
    r = math.sqrt(d2(x, z))
    rim = v["R"] + v["tilt"] * math.sin(3 * math.atan2(z - C, x - C))
    if r > rim:
        return None
    u = r / rim
    lift = min(1.0, max(0.0, (r - v["stem"]) / (rim - v["stem"])))
    bottom = v["base"] + v["rise"] * (1 - lift)
    top = bottom + v["rim"] + v["thick"] * (1 - u * u)
    return int(bottom), int(top), r


def neighbours(x, y, z):
    return [(x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)]


def small_mushroom(t, v, x, z, h, r):
    """Slender stalk with a round dome: a rim ring at h (gills under it), then a disc one and two layers up."""
    for y in range(1, h + 1):
        t.set(x, y, z, mush("mushroom_stem"))
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            d = dx * dx + dz * dz
            layers = ((h, (r - 1) ** 2 - 0.5 <= d <= r * r + 0.5, False),
                      (h + 1, d <= (r - 0.5) ** 2, True),
                      (h + 2, d <= (r - 1.5) ** 2, True))
            for y, ok, down in layers:
                if ok:
                    t.set(x + dx, y, z + dz, mush(v["small"], down=down))


def build(variant, seed):
    v = VARIANTS[variant]
    t = Template(W, 28, W, seed)
    rng = t.rng
    cells = [(x, z) for x in range(W) for z in range(W)]
    stem, Rr = mush("mushroom_stem"), v["room"]

    # Stem: a smooth slim column, hollow inside, up to the cap.
    for x, z in cells:
        for y in range(1, 16):
            if HALL ** 2 < d2(x, z) <= stem_r(v, y) ** 2:
                t.set(x, y, z, stem)

    # Skirt ring: a short collar of cap blocks under the cap, round the stem.
    for x, z in cells:
        dd = math.sqrt(d2(x, z))
        gap = (x > C and abs(z - C) <= 2) or (z > C and abs(x - C) <= 2)  # balcony and porch stay open
        if stem_r(v, 15) < dd <= stem_r(v, 15) + 1.4 and not gap:
            t.set(x, 15, z, mush(v["cap"], down=False))

    # Roots: five tapering ridges over the ground from the foot; the doorway side stays clear.
    r1 = stem_r(v, 1)
    for k, length in enumerate((3, 2, 3, 2, 1)):
        ang = k * 2 * math.pi / 5 + 0.3
        if abs(ang - math.pi / 2) < 0.7:
            continue
        for i in range(length):
            x, z = C + round((r1 + 0.5 + i) * math.cos(ang)), C + round((r1 + 0.5 + i) * math.sin(ang))
            t.set(x, 1, z, stem)

    # Hall: planked floor at ground level and air up to the room floor.
    for x, z in cells:
        if d2(x, z) <= HALL ** 2:
            t.set(x, 0, z, "dark_oak_planks")
            t.box(x, 1, z, x, FLOOR_Y - 1, z, "air")

    # The cap: a bell with a thin curled rim and a room inside.
    cap_cols = {(x, z): c for x, z in cells if (c := cap_column(v, x, z))}
    cap, room = set(), set()
    for (x, z), (bot, top, r) in cap_cols.items():
        for y in range(bot, top + 1):
            if r <= Rr and 18 <= y <= top - 2:
                room.add((x, y, z))  # air, the room
            elif y == FLOOR_Y and r <= Rr:
                continue  # floor planks, set below
            elif y <= FLOOR_Y - 1 and r <= HALL:
                continue  # the shaft of the hall
            elif x > C and abs(z - C) <= 1 and 14 <= y <= 15:
                continue  # head room over the balcony
            else:
                cap.add((x, y, z))
    for x, z in cells:
        if d2(x, z) <= Rr ** 2:
            hole = max(abs(x - C), abs(z - C)) == 2
            t.set(x, FLOOR_Y, z, "air" if hole else "dark_oak_planks")

    # Spiral stair: one block up per step, the solid under each step filled with stem.
    prev = (C, C + 3)  # the hall in front of the door
    for k, (dx, dz) in enumerate(RING):
        x, z = C + dx, C + dz
        for y in range(1, 1 + k):
            t.set(x, y, z, stem)
        move = DIR_OF[(x - prev[0], z - prev[1])]
        t.set(x, 1 + k, z, f"dark_oak_stairs[facing={move},half=bottom]")
        prev = (x, z)

    # Windows: two high, stained glass, a glowstone just inside each as the light behind them.
    wx = int(stem_r(v, 8))
    for ox, oz in ((wx, 0), (-wx, 0), (0, -wx)):
        for y in (8, 9):
            t.set(C + ox, y, C + oz, v["glass"])
        t.set(C + ox - (ox > 0) + (ox < 0), 8, C + oz - (oz > 0) + (oz < 0), "glowstone")
        sx, sz = (ox > 0) - (ox < 0), (oz > 0) - (oz < 0)
        for p in (-1, 0, 1):  # flower box under the window
            bx, bz = C + ox + sx + (p if oz else 0), C + oz + sz + (p if ox else 0)
            t.set(bx, 7, bz, "moss_block")
            t.set(bx, 8, bz, f"pink_petals[facing=north,flower_amount={rng.randint(2, 4)}]")
        for p in (-1, 1):  # open shutters beside the window
            sxp, szp = (C + ox + sx, C + p) if ox else (C + p, C + oz + sz)
            for y in (8, 9):
                t.trapdoor(sxp, y, szp, "dark_oak", "east" if ox > 0 else "west" if ox < 0 else "north")
    for y, ang in ((5, 2.2), (11, -0.8)):
        for x, z in cells:
            r, a = math.hypot(x - C, z - C), math.atan2(z - C, x - C)
            if stem_r(v, y) < r <= stem_r(v, y) + 2.2 and abs(a - ang) < 0.4:
                t.set(x, y, z, mush(v["small"], down=False))
            if stem_r(v, y) < r <= stem_r(v, y) + 1.2 and abs(a - ang) < 0.3:
                t.set(x, y + 1, z, mush(v["small"], down=True))
    door_x = int(stem_r(v, 14))
    t.set(C + door_x, 14, C, "dark_oak_door[facing=east,half=lower,hinge=left,open=false,powered=false]")
    t.set(C + door_x, 15, C, "dark_oak_door[facing=east,half=upper,hinge=left,open=false,powered=false]")
    t.box(C + 3, 13, C, C + door_x - 1, 13, C, stem)
    t.box(C + 3, 14, C, C + door_x - 1, 15, C, "air")
    for x in range(C + door_x + 1, C + door_x + 4):
        for z in (C - 1, C, C + 1):
            t.set(x, 13, z, "dark_oak_planks")
        for z in (C - 1, C + 1):
            t.set(x, 14, z, "dark_oak_fence")
    t.set(C + door_x + 3, 14, C, "dark_oak_fence")
    t.lantern(C + door_x + 2, 14, C)

    # Porch door on the south side: round-topped frame, a small porch roof, lanterns, a step.
    door_z = int(stem_r(v, 1))
    t.box(C, 1, C + 3, C, 2, C + door_z - 1, "air")
    t.set(C, 1, C + door_z, "dark_oak_door[facing=south,half=lower,hinge=left,open=false,powered=false]")
    t.set(C, 2, C + door_z, "dark_oak_door[facing=south,half=upper,hinge=left,open=false,powered=false]")
    for dx in (-1, 1):
        t.set(C + dx, 2, C + door_z, f"dark_oak_stairs[facing={DIR_OF[(dx, 0)]},half=top]")
    for dx in range(-2, 3):
        for dz in range(0, 3):
            if not (abs(dx) == 2 and dz == 0):
                t.set(C + dx, 4, C + door_z + dz, mush(v["small"], down=False))
    for dx in (-2, 2):
        for y in range(1, 4):
            t.set(C + dx, y, C + door_z + 2, "dark_oak_fence")
    for dx in (-1, 1):
        t.lantern(C + dx, 3, C + door_z + 2, hanging=True)

    # Chimney with a lit campfire on the cap; the dots keep clear of it.
    cx, cz = C + CHIMNEY[0], C + CHIMNEY[1]
    ctop = cap_cols[cx, cz][1]
    for y in range(ctop + 1, ctop + 4):
        t.set(cx, y, cz, "stone_bricks")
    t.set(cx, ctop + 4, cz, "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")

    # Twin mushroom joined by a plank bridge.
    if v["twin"]:
        small_mushroom(t, v, C + 11, C + 1, 8, 3)
        for x in range(C + 4, C + 11):
            t.set(x, 6, C + 1, "dark_oak_planks")
            for z in (C, C + 2):
                t.set(x, 7, z, "dark_oak_fence")

    # Room: only where the room air is (the cap is lower on the rim), so nothing ends up in the cap.
    def put(x, y, z, state):
        if (x, y, z) in room:
            t.set(x, y, z, state)

    bed(t, "red", C + 3, 18, C + 2)
    put(C - 3, 18, C - 2, "dark_oak_fence")
    put(C - 3, 19, C - 2, "dark_oak_slab[type=top,waterlogged=false]")
    put(C - 3, 20, C - 2, "potted_fern")
    put(C + 1, 18, C - 4, "crafting_table")
    for x, z in ((C - 5, C + 1), (C + 1, C - 5)):
        put(x, 18, z, "bookshelf")
        put(x, 19, z, "bookshelf")
    t.chest(C - 4, 18, C + 4, "north", "mushroom_house")
    for x in (C - 1, C, C + 1):
        for z in (C - 1, C):
            put(x, 18, z, "red_carpet")
    for x, z in ((C, C), (C - 2, C + 2)):
        put(x, cap_cols[x, z][1] - 2, z, "lantern[hanging=true,waterlogged=false]")
    t.entity(C - 1, 18, C + 3, "cat")

    # Hall: a lantern hanging under the floor.
    t.lantern(C, 16, C, hanging=True)

    # Ground: moss and podzol around the foot, fading out in patches; a 2-wide path to the south.
    soil = t.mix("podzol[snowy=false]", 3, "moss_block", 3, "coarse_dirt", 1)
    for x, z in cells:
        dd = math.hypot(x - C, z - C)
        if (x, 0, z) not in t.b and (dd <= 9.6 or dd <= 15.5 and rng.random() < (15.5 - dd) / 6.0 * 0.8):
            t.set(x, 0, z, soil())
    for z in range(C + door_z + 1, W):
        px = C + round(1.5 * math.sin((z - C - door_z) / 3.5))
        for x in (px, px + 1):
            if x < W:
                t.set(x, 0, z, "dirt_path")
    z0 = C + door_z + 4
    px0 = C + round(1.5 * math.sin((z0 - C - door_z) / 3.5))
    for sx in (-3, 3):
        t.set(px0 + sx, 1, z0, "dark_oak_fence")
        t.lantern(px0 + sx, 2, z0)

    # Top skin: white dots on the red cap (golden-angle spiral, flush, at least 3 red blocks apart,
    # bigger near the top); on the flat brown cap a centre disc and one thin ring of other browns.
    spots = set()
    if v["dots"]:
        placed = []
        for i in range(300):
            rho = math.sqrt((i + 0.5) / 300) * 0.85  # from the top (centre) to the rim
            ang = i * math.pi * (3 - math.sqrt(5))
            x0, z0_ = C + round(rho * v["R"] * math.cos(ang)), C + round(rho * v["R"] * math.sin(ang))
            if (x0, z0_) not in cap_cols or len(placed) >= v["dots"]:
                continue
            rad = 1.9 - 0.9 * rho / 0.85
            if math.hypot(x0 - cx, z0_ - cz) < rad + 2.5:
                continue
            if any(math.hypot(x0 - a, z0_ - b) < rad + ra + 3 for a, b, ra in placed):
                continue
            placed.append((x0, z0_, rad))
        for x0, z0_, rad in placed:
            tp0 = cap_cols[x0, z0_][1]
            for (x, z), (b, tp, r) in cap_cols.items():
                if (x - x0) ** 2 + (z - z0_) ** 2 + (tp - tp0) ** 2 <= rad * rad:
                    spots.add((x, tp, z))

    under = []
    for (x, z), (bot, top, r) in cap_cols.items():
        if (x, bot - 1, z) not in cap and t.get(x, bot - 1, z) in (None, "air") and r > HALL + 1:
            under.append((x, bot, z))
    glow = set(rng.sample(under, min(4, len(under))))
    # Inside surfaces (room, hall, hole) get the pale stem as lining; the outside stays the cap.
    inside = room | {(x, y, z) for x, z in cells if d2(x, z) <= HALL ** 2 for y in range(1, FLOOR_Y)}
    inside |= {(x, FLOOR_Y, z) for x, z in cells if max(abs(x - C), abs(z - C)) == 2 and d2(x, z) <= Rr ** 2}
    for x, y, z in cap:
        r = cap_cols[x, z][2]
        top = y == cap_cols[x, z][1]
        if (x, y, z) in spots or any(n in inside for n in neighbours(x, y, z)):
            t.set(x, y, z, stem)
        elif v["ring"] and top and r <= 3.5:
            t.set(x, y, z, "brown_terracotta")
        elif v["ring"] and top and 5.5 <= r <= 6.3:
            t.set(x, y, z, "stripped_oak_wood[axis=y]")
        elif (x, y, z) in glow:
            t.set(x, y, z, "shroomlight")
        elif (x, y, z) in under:
            a = math.atan2(z - C, x - C)  # gills: radial ribs, alternating pale stem and birch
            t.set(x, y, z, "mushroom_stem" if int(a / (math.pi / 8)) % 2 == 0 else "birch_planks")
        else:
            exposed = (x, y - 1, z) not in cap and t.get(x, y - 1, z) in (None, "air")
            t.set(x, y, z, mush(v["cap"], down=not exposed))

    # Smaller mushrooms around at four heights, and clusters of plants.
    for x, z, h, r in ((C - 9, C + 2, 4, 2), (C + 8, C + 6, 7, 2), (C - 7, C - 8, 10, 3), (C + 11, C - 4, 6, 2)):
        small_mushroom(t, v, x, z, h, r)
    for cx2, cz2 in ((C - 6, C + 8), (C + 6, C - 7), (C - 11, C - 1)):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if t.free(cx2 + dx, 1, cz2 + dz) and t.get(cx2 + dx, 0, cz2 + dz) in ("podzol", "moss_block", "coarse_dirt") \
                        and rng.random() < 0.6:
                    t.set(cx2 + dx, 1, cz2 + dz, rng.choice(["red_mushroom", "brown_mushroom"]))
    t.barrel(C - 8, 1, C + 5, table="mushroom_house")

    # Rubble of mossy stone at the foot and plants on the moss, never in the path.
    for x, z in cells:
        dd = math.hypot(x - C, z - C)
        if t.free(x, 1, z) and t.get(x, 0, z) in ("podzol", "moss_block", "coarse_dirt"):
            if 6.5 <= dd <= 8.5 and rng.random() < 0.12:
                t.set(x, 1, z, rng.choice(["mossy_cobblestone", "mossy_cobblestone_slab"]))
            elif 7.5 <= dd <= 15 and rng.random() < 0.22:
                t.set(x, 1, z, rng.choice(GARDEN))
    for (x, y, z), cell in list(t.b.items()):  # the bridge took the place of a flower box
        if cell[0] == "pink_petals" and t.get(x, y - 1, z) != "moss_block":
            del t.b[x, y, z]
    return t
