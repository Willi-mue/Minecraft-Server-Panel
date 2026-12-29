"""Witch's garden: a crooked cottage (variant 1) or a round hut on stilts (variant 2), with a garden of pumpkins and
mushrooms on a mossy islet in the swamp."""
import math

from gen_structures import DIRS, OPP, Template, bed, item, table

W, H, D = 34, 28, 34  # template size
G = 5  # y of the grass layer; the islet's foundation goes below it, down to y=0
CX, CZ = 16, 18  # centre of the islet

PLACE = {
    "biomes": ["swamp", "mangrove_swamp"],
    "ground": G,
    "adaptation": "none",  # the islet is built down to y=0, so it stands on land and in water alike
    "spacing": 28,
    "separation": 10,
    "variants": 2,
    "rules": [("mud_bricks", 0.2, "packed_mud")],
    "loot": {"chests/witch_garden_hut": table("chest", ((2, 4), [
        item("glass_bottle", 10, 1, 4), item("redstone", 8, 2, 6), item("glowstone_dust", 8, 2, 5),
        item("spider_eye", 8, 1, 3), item("nether_wart", 6, 1, 3), item("sugar", 8, 2, 6),
        item("pumpkin_seeds", 6, 2, 6), item("bone_meal", 6, 2, 6), item("lapis_lazuli", 4, 2, 5),
        item("emerald", 3), item("book", 4, enchant=True)]))},
    "soil": "grass_block",
    "look": "swamp",
}


def inside(cx, cz, rx, rz, p):
    """Cells (x, z) whose centre lies in a superellipse (p=2: ellipse, p=4: rounder square)."""
    return {(x, z) for x in range(W) for z in range(D)
            if abs((x + 0.5 - cx) / rx) ** p + abs((z + 0.5 - cz) / rz) ** p < 1}


def islet(t):
    """Mossy islet with a ragged shore, patches of moss, podzol and mud. Returns rim(x, z): positive inside."""
    p1, p2 = t.rng.uniform(0, 6.3), t.rng.uniform(0, 6.3)

    def rim(x, z):
        a = math.atan2(z - CZ, x - CX)
        return 12.4 + 0.9 * math.sin(3 * a + p1) + 0.5 * math.sin(5 * a + p2) - math.hypot(x - CX, z - CZ)

    def top(x, z):
        f = math.sin(0.45 * x + p1) * math.cos(0.4 * z + p2) + 0.6 * math.sin(0.3 * (x + z))
        if rim(x, z) < 2.2:
            return "mud"
        return "moss_block" if f > 0.55 else "podzol" if f < -0.7 else "grass_block"

    deep = t.mix("mud", 4, "dirt", 2, "packed_mud", 2, "mossy_cobblestone", 2, "muddy_mangrove_roots[axis=y]", 1)
    for x in range(W):
        for z in range(D):
            if rim(x, z) > 0:
                t.box(x, 0, z, x, G - 1, z, deep)  # foundation, no gaps down to y=0
                t.set(x, G, z, top(x, z))
    return rim


def plaster_at(x, y, z):
    """White plaster; the base and some panels between the timbers are yellow."""
    return "yellow_terracotta" if y <= G + 2 or (x + z) // 4 % 3 == 0 else "white_terracotta"


def fill(t, x0, y0, z0, x1, y1, z1, mat):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                t.set(x, y, z, mat(x, y, z))


def trail(t, rim, points, mat):
    """Two-block-wide path at ground level along the given points."""
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        n = max(abs(x1 - x0), abs(z1 - z0))
        for i in range(n + 1):
            x, z = round(x0 + (x1 - x0) * i / n), round(z0 + (z1 - z0) * i / n)
            for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)):
                if rim(x + dx, z + dz) > 0:
                    t.set(x + dx, G, z + dz, mat())


def roof(t, y0, n, cx0, cz0, bend, radii, shift, p, brim, band):
    """Hat: layers from y0 up, each a ring of blocks that shrinks and leans over to one side. Stairs at the edges,
    a drooping brim (upside-down stairs) around the first layer, terracotta band in the layers listed in band."""
    prev = set()
    for k in range(n):
        rx, rz = radii(k)
        cx = cx0 + bend * shift(k)
        cells = inside(cx, cz0, rx, rz, p)
        if k:  # each layer sits on the one below (no gaps between layers), so the tip stays attached
            cells = {c for c in cells if c in prev} or {min(prev, key=lambda c: (c[0] - cx) ** 2 + (c[1] - cz0) ** 2)}
        prev = cells
        for x, z in cells:
            edge = [d for d, (dx, dz) in DIRS.items() if (x + dx, z + dz) not in cells]
            if k in band:  # terracotta has no stairs: the band is full blocks
                t.set(x, y0 + k, z, "purple_terracotta")
                continue
            # dark prismarine in a few small patches, the rest blackstone
            patch = math.sin(0.9 * x + k) + math.cos(0.8 * z - k) > 1.85
            base = "dark_prismarine" if patch else t.rng.choice(["blackstone", "blackstone", "polished_blackstone"])
            if not edge or len(edge) == 4:
                t.set(x, y0 + k, z, base)
            else:
                t.set(x, y0 + k, z, f"{base}_stairs[facing={OPP[edge[0]]},half=bottom]")
    if brim:
        cells = inside(cx0 + bend * shift(0), cz0, *brim, p)
        inner = inside(cx0 + bend * shift(0), cz0, *radii(0), p)
        for x, z in cells - inner:
            d = [k for k, (dx, dz) in DIRS.items() if (x + dx, z + dz) in inner]
            if d:
                t.set(x, y0, z, f"blackstone_stairs[facing={OPP[d[0]]},half=top]")
            else:
                t.set(x, y0, z, "blackstone_slab[type=top,waterlogged=false]")


def house(t, bend):
    """Crooked cottage: the upper floor pushed east, its top rows leaning further, a bent hat roof with a brim,
    a porch, a leaning chimney."""
    stone = t.mix("mossy_cobblestone", 3, "mossy_stone_bricks", 2, "cobblestone", 1)
    floor, beam = "dark_oak_planks", "dark_oak_log"
    t.box(10, G, 9, 16, G, 14, floor)
    t.box(10, G + 1, 9, 16, G + 4, 14, "air")  # lower room, y 6..9
    t.box(12, G + 6, 9, 18, G + 9, 14, "air")  # upper room, y 11..14
    # Lower walls: stone base, plaster above, timber corners
    for x in range(9, 18):
        for z in range(8, 16):
            if x in (9, 17) or z in (8, 15):
                for y in range(G + 1, G + 5):
                    corner = x in (9, 17) and z in (8, 15)
                    t.set(x, y, z, f"{beam}[axis=y]" if corner else stone() if y < G + 3 else plaster_at(x, y, z))
    # Upper floor, with its edge beams sticking out over the lower walls
    t.box(9, G + 5, 8, 19, G + 5, 15, floor)
    for x in range(9, 20):
        t.set(x, G + 5, 8, f"{beam}[axis=x]")
        t.set(x, G + 5, 15, f"{beam}[axis=x]")
    for z in range(8, 16):
        t.set(9, G + 5, z, f"{beam}[axis=z]")
        t.set(19, G + 5, z, f"{beam}[axis=z]")
    # Upper walls: the top two rows lean one block further east, so the corner posts step too
    for y in range(G + 6, G + 10):
        ox = 1 if y >= G + 8 else 0
        x0, x1 = 11 + ox, 19 + ox
        for x in range(x0, x1 + 1):
            for z in range(8, 16):
                if x in (x0, x1) or z in (8, 15):
                    if x in (x0, x1) and z in (8, 15):
                        t.set(x, y, z, f"{beam}[axis=y]")
                    elif y == G + 9:
                        t.set(x, y, z, f"stripped_{beam}[axis={'x' if z in (8, 15) else 'z'}]")
                    else:
                        t.set(x, y, z, plaster_at(x, y, z))
    fill(t, 9, G + 6, 8, 10, G + 9, 15, plaster_at)  # the west end of the upper floor is solid above the lower room
    fill(t, 19, G + 8, 8, 19, G + 9, 15, plaster_at)  # fills the gap the leaning rows leave
    t.box(9, G + 10, 8, 10, G + 10, 15, "blackstone_slab[type=bottom,waterlogged=false]")
    # Diagonal brace on the north wall: a stepped row of stairs
    for x in range(12, 19):
        t.set(x, 14 - (x - 12) // 2, 8, "dark_oak_stairs[facing=east,half=top,shape=straight,waterlogged=false]")
    # Posts holding the overhang over the lower east wall
    for x, z in ((18, 8), (18, 15), (19, 8), (19, 15), (19, 11)):
        t.box(x, G + 1, z, x, G + 4, z, f"{beam}[axis=y]")
    roof(t, G + 10, 13, 15.5, 12.0, bend, lambda k: (max(0.6, 4.9 - 0.42 * k), max(0.6, 4.2 - 0.36 * k)),
         lambda k: 0.12 * k + 0.012 * k * k, 4, (6.2, 5.5), (2, 3))
    chimney(t, bend)
    windows(t)
    rooms(t)
    porch(t, beam)


def chimney(t, bend):
    """Two by two stack from the hearth up through the roof; it leans one block more every four blocks,
    with a lit campfire at the top for smoke."""
    stone = t.mix("mossy_stone_bricks", 3, "mossy_cobblestone", 2, "stone_bricks", 1)
    for y in range(G, 22):  # from the hearth through the north wall, then one row further out above the roof
        x0 = 11 + bend * min(2, max(0, (y - 10) // 4))
        for x in (x0, x0 + 1):
            for z in ((7, 8) if y <= 10 else (6, 7)):
                t.set(x, y, z, stone())
    for x in (x0, x0 + 1):
        for z in (6, 7):
            t.set(x, 22, z, stone())
    t.set(x0, 23, 6, "campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]")


def windows(t):
    """Odd yellow glass windows, a wider one with shutters on the west wall, lit from inside by lanterns."""
    pane = "yellow_stained_glass_pane"
    for x, y, z in ((16, 7, 8), (15, 8, 8), (16, 8, 8), (16, 9, 8),  # lower north
                    (9, 7, 10), (9, 7, 11), (9, 7, 12), (9, 8, 10), (9, 8, 11), (9, 8, 12),  # lower west, 3 by 2
                    (19, 11, 12), (19, 12, 11), (19, 12, 12), (19, 12, 13), (19, 13, 12),  # upper east
                    (15, 11, 15), (14, 12, 15), (15, 12, 15), (16, 12, 15), (15, 13, 15)):  # upper south
        t.set(x, y, z, pane)
    for z, y in ((9, 7), (9, 8), (13, 7), (13, 8)):  # shutters, open, flat against the wall
        t.set(8, y, z, "dark_oak_trapdoor[facing=west,half=top,open=true,powered=false,waterlogged=false]")


def rooms(t):
    """Hearth with the cauldron over the fire, shelves with pots and candles, bed, desk, brewing stand, cat."""
    # Lower room: the door is on the south wall, the ladder climbs the north wall through the upper floor
    t.set(12, G, 9, "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    t.set(12, G + 1, 9, "water_cauldron[level=3]")
    t.set(11, G + 1, 9, "mossy_stone_bricks")
    t.set(13, G + 1, 9, "mossy_stone_bricks")
    for z in range(10, 15):
        t.set(10, G + 1, z, "bookshelf")
    t.set(10, G + 2, 10, "candle[candles=3,lit=true,waterlogged=false]")
    t.pot(10, G + 2, 12, "east")
    t.set(10, G + 2, 14, "candle[candles=2,lit=true,waterlogged=false]")
    t.set(16, G + 1, 10, "lectern[facing=west,has_book=true,powered=false]")
    t.set(16, G + 1, 12, "brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=true]")
    t.chest(16, G + 1, 14, "west", "witch_garden_hut")
    t.lantern(13, G + 4, 11, hanging=True)
    t.set(14, G + 1, 14, "red_carpet")  # the cat's cushion
    t.entity(14, G + 1, 12, "cat", variant="minecraft:all_black")
    for y in range(G + 1, G + 6):
        t.set(14, y, 9, "ladder[facing=south,waterlogged=false]")
    for y, half in ((G + 1, "lower"), (G + 2, "upper")):  # closed door in the south wall
        t.set(12, y, 15, f"dark_oak_door[facing=north,half={half},hinge=left,open=false,powered=false]")
    # Upper room: bed, shelves on the east wall, hanging lantern
    bed(t, "purple", 17, G + 6, 13)
    t.set(18, G + 6, 9, "bookshelf")
    t.set(18, G + 6, 10, "bookshelf")
    t.set(18, G + 7, 10, "candle[candles=2,lit=true,waterlogged=false]")
    t.pot(18, G + 7, 9, "west")
    t.lantern(15, G + 9, 11, hanging=True)


def porch(t, beam):
    """Little porch over the front step: two posts, a flat roof, a hanging lantern."""
    for x in (11, 13):
        t.box(x, G + 1, 16, x, G + 3, 16, f"{beam}[axis=y]")
    for x in (11, 12, 13):
        t.set(x, G + 4, 16, "dark_oak_slab[type=bottom,waterlogged=false]")
    t.lantern(12, G + 3, 16, hanging=True)
    t.set(14, G + 1, 16, "dark_oak_fence")  # a broom leaning on the porch
    t.set(14, G + 2, 16, "hay_block[axis=y]")


def hut(t, bend):
    """Variant 2: a round one-storey hut on stilts over the swamp, reached by a short staircase from the path,
    with a tall hat that is straight for a while and then bends over."""
    cx, cz = 21.5, 11.5
    stone = t.mix("mossy_cobblestone", 3, "mossy_stone_bricks", 2)
    beam = "dark_oak_log"
    for x, z in inside(cx, cz, 4.3, 4.3, 2):  # floor, on stilts
        t.set(x, G + 4, z, "dark_oak_planks")
    for a in range(6):  # stilts go down to y=0, so they stand in water too
        x = math.floor(cx + 3.4 * math.cos(a * math.pi / 3))
        z = math.floor(cz + 3.4 * math.sin(a * math.pi / 3))
        t.box(x, 0, z, x, G + 3, z, f"{beam}[axis=y]")
    for x in range(W):
        for z in range(D):
            d = math.hypot(x + 0.5 - cx, z + 0.5 - cz)
            if 3.6 <= d < 4.3:
                for y in range(G + 5, G + 9):
                    t.set(x, y, z, stone() if y == G + 5 else plaster_at(x, y, z))
            elif d < 3.6:
                t.box(x, G + 5, z, x, G + 8, z, "air")
    for y in (G + 5, G + 6):  # door on the south side, with stairs up from the path
        half = "lower" if y == G + 5 else "upper"
        t.set(21, y, 15, f"dark_oak_door[facing=north,half={half},hinge=left,open=false,powered=false]")
    t.set(21, G + 4, 15, "dark_oak_planks")  # the threshold
    for i in range(4):  # steps up to it, on mud bricks
        t.set(21, G + 1 + i, 19 - i, "dark_oak_stairs[facing=north,half=bottom]")
        for y in range(G + 1, G + 1 + i):
            t.set(21, y, 19 - i, "mud_bricks")
        t.box(21, G + 2 + i, 19 - i, 21, G + 4 + i, 19 - i, "air")
    # Round windows of yellow glass at three points of the wall
    for a in (0, 2, 4):
        ang = a * math.pi / 3 + 0.3
        x, z = math.floor(cx + 3.95 * math.cos(ang)), math.floor(cz + 3.95 * math.sin(ang))
        for y in (G + 6, G + 7):
            t.set(x, y, z, "yellow_stained_glass_pane")
    # Furniture: bed, cauldron, bookshelf with candle, chest, lectern, cat
    bed(t, "purple", 19, G + 5, 11)
    t.set(20, G + 5, 14, "water_cauldron[level=3]")
    t.set(23, G + 5, 11, "bookshelf")
    t.set(23, G + 6, 11, "candle[candles=2,lit=true,waterlogged=false]")
    t.chest(23, G + 5, 13, "west", "witch_garden_hut")
    t.set(21, G + 5, 9, "lectern[facing=south,has_book=true,powered=false]")
    t.lantern(21, G + 8, 11, hanging=True)
    t.entity(22, G + 5, 12, "cat", variant="minecraft:all_black")
    radius = lambda k: (r := 4.6 if k <= 5 else max(0.6, 4.6 - 0.45 * (k - 5)), r)
    roof(t, G + 9, 13, cx, cz, bend, radius, lambda k: 0.25 * max(0, k - 5) ** 1.5, 2, (5.8, 5.8),
         (1, 2))


def garden(t, rim, mirror):
    """South of the house: crooked fence with a gate arch, pumpkins, herb beds, pond, huge mushroom, scarecrow,
    dead tree, jetty. Variant 2 mirrors the garden to the other side."""
    rng = t.rng

    def gx(x):
        return W - 1 - x if mirror else x

    def span(a, b):
        return sorted((gx(a), gx(b)))

    # Winding path from the front step (door) to the jetty
    trail(t, rim, [(gx(12), 16), (gx(12), 18), (gx(18), 18), (gx(22), 17)],
          t.mix("packed_mud", 3, "mud_bricks", 2, "mossy_stone_bricks", 1))
    # Continuous crooked fence with a gate in the middle, under an arch of logs
    for x in range(8, 26):
        z = 27 + round(1.2 * math.sin(x * 0.55))
        if rim(x, z) > 1 and x != 16:
            t.set(x, G + 1, z, "dark_oak_fence")
    fz = 27 + round(1.2 * math.sin(16 * 0.55))
    t.set(16, G + 1, fz, "dark_oak_fence_gate[facing=north,in_wall=false,open=false,powered=false]")
    for x in (15, 17):
        t.box(x, G + 1, fz, x, G + 2, fz, "dark_oak_log[axis=y]")
    for x in (15, 16, 17):
        t.set(x, G + 3, fz, "stripped_dark_oak_log[axis=x]")
    # Pumpkin patch: ten pumpkins and three jack o'lanterns
    for x, z in ((21, 20), (23, 20), (22, 22), (25, 21), (20, 22), (24, 23), (22, 24)):
        t.set(gx(x), G + 1, z, "pumpkin")
    for x, z in ((24, 21), (23, 23), (21, 22)):
        t.set(gx(x), G + 1, z, "jack_o_lantern[facing=south]")
    for x, z in ((20, 20), (25, 23), (21, 24), (24, 25)):  # a few leaves between the vines' ground
        t.set(gx(x), G + 1, z, "oak_leaves")
    # Stone-free herb beds with low, irregular edges of moss and mossy slabs
    herb_bed(t, rng, 12, 22, 14, 24)
    bx0, bx1 = span(6, 8)
    herb_bed(t, rng, bx0, 19, bx1, 21)
    # Big cauldron on a tripod over a soul campfire, with two stools
    t.set(16, G, 20, "soul_campfire[facing=north,lit=true,waterlogged=false]")
    t.set(16, G + 1, 20, "water_cauldron[level=3]")
    for x, z in ((15, 19), (17, 19), (16, 21)):
        t.set(x, G + 1, z, "dark_oak_fence")
        t.set(x, G + 2, z, "dark_oak_fence")
    t.set(13, G + 1, 20, "dark_oak_slab[type=bottom,waterlogged=false]")
    t.set(19, G + 1, 20, "dark_oak_slab[type=bottom,waterlogged=false]")
    # Mushroom ring around a small brown huge mushroom, plus the huge red one with a taller stem
    for x, z in ((18, 21), (19, 21), (19, 22), (19, 23), (18, 23), (17, 23)):
        t.set(gx(x), G + 1, z, rng.choice(["red_mushroom", "brown_mushroom"]))
    mushroom(t, gx(24), 25, 4, "red", 2)
    mushroom(t, gx(20), 27, 2, "brown", 1)
    # Scarecrow: fence post, hay body, jack o'lantern head, sticks for arms
    x = gx(26)
    t.set(x, G + 1, 20, "dark_oak_fence")
    t.set(x, G + 2, 20, "hay_block[axis=y]")
    t.set(gx(25), G + 2, 20, "stripped_dark_oak_log[axis=x]")
    t.set(gx(27), G + 2, 20, "stripped_dark_oak_log[axis=x]")
    t.set(x, G + 3, 20, "jack_o_lantern[facing=south]")
    # Herb drying rack: a log bar on two posts, with hanging moss
    for z in (20, 23):
        t.set(gx(11), G + 1, z, "dark_oak_fence")
        t.set(gx(11), G + 2, z, "dark_oak_fence")
    for z in range(20, 24):
        t.set(gx(11), G + 3, z, "stripped_dark_oak_log[axis=z]")
    t.set(gx(11), G + 2, 21, "pale_hanging_moss[tip=true]")
    t.set(gx(11), G + 2, 22, "pale_hanging_moss[tip=true]")
    # Pond, closed by mud on all sides, with lily pads
    px0, px1 = 17, 20  # the same place in both variants, clear of the mirrored beds
    for x in range(px0, px1 + 1):
        for z in range(23, 27):
            edge = x in (px0, px1) or z in (23, 26)
            t.set(x, G, z, "mud" if edge else "water[level=0]")
    t.set(px0 + 1, G + 1, 24, "lily_pad")
    t.set(px1 - 1, G + 1, 25, "lily_pad")
    # Dead twisted tree with bare branches and hanging lanterns
    x = gx(27)
    for y in range(G + 1, G + 7):
        t.set(x, y, 18, "mangrove_log[axis=y]")
    t.set(gx(26), G + 5, 18, "mangrove_log[axis=x]")
    t.set(gx(28), G + 6, 18, "mangrove_log[axis=x]")
    t.set(x, G + 6, 17, "mangrove_log[axis=z]")
    for bx, by, bz in ((gx(26), G + 4, 18), (gx(28), G + 5, 18), (x, G + 5, 17)):  # lanterns hang from the branches
        t.set(bx, by, bz, "lantern[hanging=true,waterlogged=false]")
    # Lamp posts
    for x, z in ((gx(20), 16), (gx(16), 25)):
        t.set(x, G + 1, z, "dark_oak_fence")
        t.set(x, G + 2, z, "lantern[hanging=false,waterlogged=false]")
    # Jetty on pillars into the water, ending in a lamp post
    for x in range(23, 31):
        for z in (17, 18):
            t.set(gx(x), G, z, "mangrove_planks")
    for x in (26, 29):
        for z in (17, 18):
            t.box(gx(x), 0, z, gx(x), G - 1, z, "mangrove_log[axis=y]")
    t.set(gx(30), G + 1, 17, "mangrove_fence")
    t.set(gx(30), G + 2, 17, "lantern[hanging=false,waterlogged=false]")
    # Fireflies and a fallen branch
    t.set(gx(12), G + 1, 26, "firefly_bush")
    t.set(gx(22), G + 1, 25, "firefly_bush")
    for x in (gx(10), gx(11)):
        t.set(x, G + 1, 25, "mangrove_log[axis=x]")
    # Grass, ferns and moss carpets fill the rest of the islet
    plants = ["short_grass", "fern", "short_grass", "fern", "dead_bush", "moss_carpet", "azure_bluet"]
    for x in range(W):
        for z in range(D):
            if rim(x, z) > 0 and t.get(x, G, z) in ("grass_block", "moss_block", "podzol", "coarse_dirt", "mud") \
                    and t.free(x, G + 1, z) and rng.random() < 0.18:
                t.set(x, G + 1, z, rng.choice(plants))


def herb_bed(t, rng, x0, z0, x1, z1):
    """Coarse dirt bed with low, irregular edges (mossy slabs and walls, some gaps) and flowers inside."""
    t.box(x0, G, z0, x1, G, z1, "coarse_dirt")
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
                if rng.random() < 0.8:
                    t.set(x, G + 1, z, rng.choice(["mossy_cobblestone_slab[type=bottom,waterlogged=false]",
                                                   "mossy_cobblestone_wall"]))
            else:
                t.set(x, G + 1, z, rng.choice(["allium", "blue_orchid", "azure_bluet", "lily_of_the_valley", "fern"]))


def mushroom(t, x, z, h, colour, r):
    """Huge mushroom: stem of h blocks and a round cap of radius r+2 whose outer faces show the cap colour."""
    stem = "mushroom_stem[down=false,east=true,north=true,south=true,up=false,west=true]"
    for y in range(G + 1, G + 1 + h):
        t.set(x, y, z, stem)
    cap = {(x + i, z + j) for i in range(-r - 1, r + 2) for j in range(-r - 1, r + 2) if i * i + j * j <= (r + 0.5) ** 2}
    for cx, cz in cap:
        faces = {k: str((cx + dx, cz + dz) not in cap).lower() for k, (dx, dz) in DIRS.items()}
        faces |= {"up": "true", "down": "false"}
        t.set(cx, G + 1 + h, cz, f"{colour}_mushroom_block[" + ",".join(f"{k}={v}" for k, v in faces.items()) + "]")


def build(variant, seed):
    t = Template(W, H, D, seed)
    rim = islet(t)
    if variant == 1:
        house(t, 1)  # the roof leans east
    else:
        hut(t, -1)  # the round hut's roof leans west
    garden(t, rim, variant == 2)
    return t
