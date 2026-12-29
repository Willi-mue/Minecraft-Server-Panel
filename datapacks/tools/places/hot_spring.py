"""A hot spring in the snow: stepped rock terraces round a steaming pool, a lantern jetty, an onsen or a pavilion."""
import math

from gen_structures import Template, bed, item, table

G = 5  # y of the ground layer: the pool is sunk below it, the buildings stand on it
W, H, D = 40, 20, 36
BUBBLE = "bubble_column[drag=false]"  # rises from soul sand, never freezes, pushes swimmers up gently
BANDS = ("stone", "andesite", "tuff", "stone", "deepslate", "smooth_basalt", "andesite", "mossy_cobblestone")
PLACE = {
    "biomes": ["snowy_plains", "snowy_taiga", "grove"],
    "ground": G,
    "adaptation": "none",
    "spacing": 34,
    "separation": 12,
    "variants": 2,
    "rules": [("cobblestone", 0.25, "mossy_cobblestone"), ("stone_bricks", 0.2, "mossy_stone_bricks")],
    "loot": {
        "chests/hot_spring_locker": table("chest", ((2, 4), [
            item("bread", 10, 1, 3), item("apple", 8, 1, 3), item("dried_kelp", 10, 2, 6), item("honey_bottle", 6),
            item("glass_bottle", 8, 1, 3), item("cookie", 6, 2, 4), item("bowl", 6, 1, 3), item("leather", 5, 1, 2)])),
        "chests/hot_spring_towels": table("chest", ((2, 4), [
            item("white_wool", 8, 1, 3), item("sweet_berries", 8, 2, 6), item("string", 6, 1, 4), item("bread", 8, 1, 3),
            item("dried_kelp", 8, 2, 5), item("glow_berries", 5, 1, 3)])),
    },
    "soil": "snow_block",
    "look": "snowy_plains",
}


def cells(t, cx, cz, r):
    """Cells of the square around (cx, cz) that lie inside the template."""
    for x in range(max(0, cx - r), min(W, cx + r + 1)):
        for z in range(max(0, cz - r), min(D, cz + r + 1)):
            yield x, z


def edge(x, z, cx, cz, a, b, ph):
    """Distance to a pool or rock edge in units of the edge: < 1 inside. The outline is wobbly, not an ellipse."""
    dx, dz = x - cx, z - cz
    th = math.atan2(dz, dx)
    return math.hypot(dx / a, dz / b) / (1 + 0.12 * math.sin(2 * th + ph) + 0.06 * math.cos(3 * th))


def column(t, x, z, y0, y1):
    """Rock in horizontal strata: each 6x6 zone has its own band order, so cliffs read as layered, not speckled."""
    zone = (x // 6 + z // 6) * 2
    for y in range(y0, y1 + 1):
        t.set(x, y, z, BANDS[(y // 2 + zone) % len(BANDS)])


def ledge(t, x0, x1, z0, z1, top):
    """A flat rock shelf, its corners worn off."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x in (x0, x1) and z in (z0, z1)) and t.rng.random() < 0.6:
                continue
            column(t, x, z, 0, top)


def massif(t, cx, cz, rx, rz, top):
    """A rock mass with an organic outline (superellipse plus noise), stepping down in ledges towards the pool.
    The back gets drifts of snow, calcite shows only as a few single patches on the front edge."""
    for x, z in cells(t, cx, cz, int(max(rx, rz)) + 2):
        dx, dz = (x - cx) / rx, (z - cz) / rz
        wobble = 1 + 0.12 * math.sin(3 * math.atan2(dz, dx) + 1.0) + t.rng.uniform(-0.06, 0.06)
        if (abs(dx) ** 3 + abs(dz) ** 3) ** (1 / 3) / wobble >= 1:
            continue
        h = top - min(3, int(max(0, dz + 1) * 1.5))  # three ledges from the back to the front
        column(t, x, z, 0, h)
        if h == top and t.chance(0.5):
            t.set(x, h + 1, z, "snow[layers=2]")  # drifts on the back, thin enough to read as snow
        elif dz > 0.5 and t.chance(0.06):
            t.set(x, h, z, "calcite")


def boulder(t, cx, cz, r, top):
    """A dome of rock, the top at `top`, the edge sinking into the ground."""
    for x, z in cells(t, cx, cz, math.ceil(r)):
        d = math.hypot(x - cx, z - cz) + t.rng.uniform(-0.5, 0.5)
        if d < r:
            h = int(G + (top - G) * (1 - (d / r) ** 2))
            if h >= G:
                column(t, x, z, 0, h)


def pool(t, cx, cz, a, b, ph, s, skirt):
    """Sunk pool, water surface at y=s: soul sand floor and still bubble columns (plain water would freeze), rock all round.
    The rim stands above the surface with boulders of different height; rock slopes out over `skirt` cells to the ground."""
    for x, z in cells(t, cx, cz, int(max(a, b) + skirt + 3)):
        k = edge(x, z, cx, cz, a, b, ph)
        if k < 1 and t.rng.random() < 0.03:  # a boulder standing in the water
            column(t, x, z, 0, s + t.rng.choice((0, 1)))
        elif k < 1:
            t.set(x, s - 3, z, "soul_sand")
            for y in range(s - 2, s + 1):
                t.set(x, y, z, BUBBLE)
            for y in range(s + 1, s + 4):
                t.set(x, y, z, "air")
        elif k < 1 + 2 / a:
            r = t.rng.random()
            column(t, x, z, 0, s + 1 + ((r > 0.55) + (r > 0.85)) * (skirt > 0))  # flat rim without a skirt
        elif k < 1 + (2 + skirt) / a:
            top = s + 1 - int((k - 1) * a - 2)
            if top >= G:
                column(t, x, z, 0, top)


def melt(t, cx, cz, a, b, reach):
    """Bare earth and moss where the warm water has melted the snow, fading out into the snow."""
    for x, z in cells(t, cx, cz, reach + 2):
        k = edge(x, z, cx, cz, a, b, 0)
        if 1 < k < reach and t.get(x, G, z) is None and t.chance(0.9 - (k - 1) / reach):
            t.set(x, G, z, t.mix("moss_block", 4, "coarse_dirt", 3, "rooted_dirt", 1, "podzol", 2, "gravel", 1)())
            if t.get(x, G, z) == "moss_block" and t.chance(0.35):
                t.set(x, G + 1, z, "moss_carpet")


def steam(t, cx, cz, a, b, ph, deg):
    """Lit campfire on hay in the rim, rock on each side so nobody walks into it; its smoke rises above the rim."""
    around = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for r, turn in ((r, turn) for r in (1.2, 1.1, 1.3, 1.0, 1.4) for turn in (0, 5, -5, 10, -10, 15, -15, 20, -20)):
        th = math.radians(deg + turn)
        x, z = round(cx + a * r * math.cos(th)), round(cz + b * r * math.sin(th))
        k = edge(x, z, cx, cz, a, b, ph)
        if 1 <= k < 1 + 2 / a and all(edge(x + dx, z + dz, cx, cz, a, b, ph) >= 1 for dx, dz in around):
            t.set(x, G, z, "hay_block[axis=y]")
            t.set(x, G + 1, z, "campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]")
            t.set(x, G + 2, z, "air")
            return


def stone_lantern(t, x, z):
    """Japanese garden lantern: chiseled base, short shaft, slab cap, lantern on top."""
    t.set(x, G, z, "stone_bricks")
    t.set(x, G + 1, z, "chiseled_stone_bricks")
    t.set(x, G + 2, z, "stone_brick_wall")
    t.set(x, G + 3, z, "stone_brick_slab")
    t.lantern(x, G + 4, z)


def bank(t, x0, z0, z1):
    """Stone landing at ground level and one step up onto the deck at x0."""
    for x in range(x0 - 3, x0):
        for z in range(z0, z1 + 1):
            t.set(x, G, z, "stone_bricks")
    for z in range(z0, z1 + 1):
        t.set(x0 - 1, G + 1, z, "stone_brick_stairs[facing=east]")


def deck(t, x0, x1, z0, z1, piles=(), ends=False, gap=()):
    """Planks over the water with railings and lanterns; piles stand in the pool. ends: railing across the ends,
    except at the rows `gap` where the jetty comes in."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            t.set(x, G + 1, z, "spruce_planks")
            t.set(x, G + 2, z, "air")  # rock bumps of the rim must not block the walk
            t.set(x, G + 3, z, "air")
        for z in (z0, z1):
            t.set(x, G + 2, z, "spruce_fence")
    for z in range(z0, z1 + 1):
        if ends and z not in gap:
            for x in (x0, x1):
                t.set(x, G + 2, z, "spruce_fence")
    for x, z in piles:
        t.box(x, G - 2, z, x, G, z, "spruce_fence")
    for x in range(x0 + 1, x1, 4):
        t.lantern(x, G + 3, z0)


def path(t, stones):
    """Stepping stones on the snow: slabs at ground level, so the way up stays one half-step."""
    for x, z in stones:
        t.set(x, G, z, "stone_bricks")
        t.set(x, G + 1, z, "stone_brick_slab")


def paper(t, x0, x1, z0, z1):
    """Walls on the outline of a rectangle: white paper panels in dark frames, sill and lintel of planks."""
    for x, z in ((x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)):
        if x not in (x0, x1) and z not in (z0, z1):
            continue
        along = z in (z0, z1)
        i, n = (x - x0, x1 - x0) if along else (z - z0, z1 - z0)
        post = i % 5 == 0 or i == n
        t.set(x, G + 2, z, "spruce_planks")
        for y in (G + 3, G + 4):
            t.set(x, y, z, "stripped_spruce_log[axis=y]" if post else "white_stained_glass")
        t.set(x, G + 5, z, f"stripped_spruce_log[axis={'x' if along else 'z'}]")


def roof(t, x0, x1, z0, z1, y, under, stair, full, ridge_x, layers=4, lift=False):
    """Pitched roof: each layer steps in by one block on both slopes, the eaves overhang the walls, the gable ends
    are solid. The underside of the first layer is `under`; the ridge gets a beam and end ornaments.
    At most `layers` steps; a wider roof ends in a flat top."""
    along = range(x0, x1 + 1) if ridge_x else range(z0, z1 + 1)
    lo, hi = (z0, z1) if ridge_x else (x0, x1)
    k = 0
    while hi - lo >= 2 and k < layers:
        for a in along:
            for c in range(lo, hi + 1):
                x, z = (a, c) if ridge_x else (c, a)
                if c in (lo, hi):
                    facing = ("south" if c == lo else "north") if ridge_x else ("east" if c == lo else "west")
                    corner = lift and k == 0 and a in (along[0], along[-1])
                    t.set(x, y + k, z, f"{stair}_stairs[facing={facing},half={'top' if corner else 'bottom'}]")
                else:
                    t.set(x, y + k, z, under if k == 0 else full)
        lo, hi, k = lo + 1, hi - 1, k + 1
    mid = (lo + hi) // 2
    for a in along:
        for c in range(lo, hi + 1):
            x, z = (a, c) if ridge_x else (c, a)
            t.set(x, y + k, z, f"{stair}_slab[type=top]")
        x, z = (a, mid) if ridge_x else (mid, a)
        t.set(x, y + k + 1, z, f"stripped_spruce_log[axis={'x' if ridge_x else 'z'}]")
    for a in (along[0], along[-1]):  # ridge ends: ornaments
        x, z = (a, mid) if ridge_x else (mid, a)
        t.set(x, y + k + 2, z, "chiseled_deepslate")


def house(t):
    """Onsen: white paper walls in dark frames, a veranda (engawa) facing the pool, a steep roof with rafters."""
    x0, x1, z0, z1 = 27, 36, 13, 21
    t.box(x0 - 2, G, z0, x0 - 1, G, z1, "stone_bricks")  # veranda plinth
    t.box(x0 - 2, G + 1, z0, x0 - 1, G + 1, z1, "cherry_planks")
    for z in (z0, 17):  # veranda posts, the south end stays open to the stepping stones
        t.box(x0 - 2, G + 2, z, x0 - 2, G + 5, z, "stripped_spruce_log[axis=y]")
    t.box(x0, G, z0, x1, G, z1, "stone_bricks")  # plinth
    t.box(x0, G + 1, z0, x1, G + 1, z1, "cherry_planks")
    paper(t, x0, x1, z0, z1)
    t.box(x0, G + 2, 16, x0, G + 3, 18, "air")  # sliding-door opening from the veranda
    t.box(x0, G + 4, 16, x0, G + 4, 18, "red_wool")  # noren over the door
    t.box(x0 + 1, G + 5, z0 + 1, x1 - 1, G + 5, z1 - 1, "spruce_planks")  # ceiling
    roof(t, x0 - 3, x1 + 1, z0 - 2, z1 + 2, G + 6, "spruce_planks", "deepslate_tile", "deepslate_tiles", ridge_x=False)
    for z in range(z0 - 2, z1 + 3, 2):  # rafters under the eaves
        t.set(x0 - 3, G + 5, z, "stripped_spruce_log[axis=x]")
        t.set(x1 + 1, G + 5, z, "stripped_spruce_log[axis=x]")
    # Paper partition between changing room and bath, opening in the middle
    px = 31
    for z in range(z0 + 1, z1):
        for y in range(G + 2, G + 5):
            if z in (16, 17, 18) and y < G + 4:
                t.set(px, y, z, "air")
            elif y == G + 2:
                t.set(px, y, z, "spruce_planks")
            else:
                t.set(px, y, z, "stripped_spruce_log[axis=y]" if z in (14, 20) else "white_stained_glass_pane")
        t.set(px, G + 5, z, "stripped_spruce_log[axis=z]")
    # Changing room: benches, towels, a chest and a barrel of towels, a hanging lantern
    for x in range(28, 31):
        t.set(x, G + 2, 14, "cherry_slab")
        t.set(x, G + 2, 20, "cherry_slab")
    t.chest(28, G + 2, 15, "east", "hot_spring_locker")
    t.barrel(30, G + 2, 15, table="hot_spring_towels")
    t.set(28, G + 2, 19, "white_wool")
    t.set(28, G + 3, 19, "white_carpet")
    t.set(29, G + 2, 17, "white_carpet")
    t.lantern(29, G + 4, 18, hanging=True)
    # Bath: indoor tub sunk into the floor, bubbling, closed by stone all round
    t.box(32, G - 1, 15, 35, G - 1, 19, "stone_bricks")
    t.box(33, G - 1, 16, 34, G - 1, 18, "soul_sand")
    t.box(32, G, 15, 35, G, 19, "stone_bricks")
    t.box(33, G, 16, 34, G + 1, 18, BUBBLE)
    t.set(35, G + 1, 14, "stone_bricks")  # stove on a hearth
    t.set(35, G + 2, 14, "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    bed(t, "white", 35, G + 2, 20)
    t.lantern(33, G + 4, 17, hanging=True)


def pavilion(t):
    """Open pavilion with a pale roof on posts, over a small pool in its deck; benches, a stove, a chest and a barrel."""
    x0, x1, z0, z1 = 19, 31, 12, 22
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            t.set(x, G + 1, z, "cherry_planks")
            t.set(x, G + 2, z, "air")  # rock bumps of the rim must not block the walk
            t.set(x, G + 3, z, "air")
    pool(t, 27, 27, 3.5, 3, 2.0, G, 0)  # open basin in front of the pavilion, visible from above
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1), (x0 + 6, z0), (x0 + 6, z1)):
        t.box(x, G + 2, z, x, G + 5, z, "stripped_spruce_log[axis=y]")
    roof(t, x0 - 2, x1 + 2, z0 - 2, z1 + 2, G + 6, "spruce_planks", "stone_brick", "stone_bricks", ridge_x=True, lift=True)
    for z in (13, 14):
        t.set(x0 + 2, G + 2, z, "cherry_slab")
    for z in (20, 21):
        t.set(x1 - 2, G + 2, z, "cherry_slab")
    t.lantern(23, G + 5, 17, hanging=True)
    t.lantern(27, G + 5, 17, hanging=True)
    t.chest(30, G + 2, 13, "south", "hot_spring_locker")
    t.barrel(x0 + 2, G + 2, 21, table="hot_spring_towels")
    t.set(25, G + 1, 21, "stone_bricks")  # stove on a hearth
    t.set(25, G + 2, 21, "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")


def torii(t, x, z0, z1):
    """A red gate in front of the path: two round posts (walls), a lower beam between them, an upper beam
    with upturned ends (stairs) and a dark cap. 6 high."""
    for z in (z0, z1):
        t.set(x, G, z, "stone_bricks")
        for y in range(G + 1, G + 5):
            t.set(x, y, z, "red_nether_brick_wall")
    for z in range(z0 + 1, z1):
        t.set(x, G + 4, z, "red_concrete")  # lower beam, above head room
    for z in range(z0, z1 + 1):
        t.set(x, G + 5, z, "red_concrete")
    t.set(x, G + 5, z0 - 1, "red_concrete_stairs[facing=south,half=top]")
    t.set(x, G + 5, z1 + 1, "red_concrete_stairs[facing=north,half=top]")
    for z in range(z0 - 1, z1 + 2):
        t.set(x, G + 6, z, "dark_oak_slab")


def tree(t, x, z):
    """A cherry tree with a bent trunk leaning over the pool and a wide flat crown; petals only on moss or grass."""
    t.set(x, G, z, "moss_block")
    for y in range(G + 1, G + 6):
        lean = (y - G - 1) // 2  # the trunk bends towards the pool
        t.set(x - lean, y, z + lean, "cherry_wood[axis=y]" if y == G + 1 else "cherry_log[axis=y]")
    cx, cz = x - 2, z + 2  # crown centre
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            for y in (G + 5, G + 6):
                if dx * dx + dz * dz < (4 if y == G + 6 else 12.25) and t.get(cx + dx, y, cz + dz) is None:
                    t.set(cx + dx, y, cz + dz, "cherry_leaves")
    for x2, z2 in cells(t, x, z, 3):
        if t.get(x2, G, z2) in ("moss_block", "grass_block") and t.free(x2, G + 1, z2) and t.chance(0.5):
            t.set(x2, G + 1, z2, "pink_petals[facing=north,flower_amount=2]")


def foundation(t):
    """Stone and dirt under the ground layer, only under and just around what is built, with a ragged edge."""
    used = {(x, z) for (x, y, z) in t.b if y >= G - 3}
    for x in range(W):
        for z in range(D):
            near = any((x + dx, z + dz) in used for dx in range(-2, 3) for dz in range(-2, 3))
            if not near or ((x, z) not in used and t.chance(0.4)):
                continue
            for y in range(G):
                if t.get(x, y, z) is None:
                    t.set(x, y, z, t.mix("stone", 4, "cobblestone", 2, "dirt", 3, "gravel", 1)())


def build(variant, seed):
    t = Template(W, H, D, seed)
    if variant == 1:
        # Cascading terraces: upper basin -> middle basin -> main pool, each step lower
        massif(t, 8, 6, 7, 5.5, G + 4)  # rock mass touching the main pool's north rim
        pool(t, 5, 4, 1.8, 1.6, 0.5, G + 3, 0)  # 3-4 wide basin on the top ledge
        boulder(t, 21, 12, 2.5, G + 2)
        boulder(t, 3, 23, 2.2, G + 1)
        boulder(t, 19, 27, 3.5, G + 1)
        pool(t, 13, 17, 8, 6, 0.8, G, 2)
        melt(t, 13, 17, 8, 6, 8)
        deck(t, 3, 9, 16, 18, piles=[(6, 16), (6, 18), (8, 16), (8, 18)])
        deck(t, 10, 14, 14, 20, piles=[(10, 14), (14, 14), (10, 20), (14, 20), (12, 17)], ends=True, gap=(16, 17, 18))
        bank(t, 3, 16, 18)
        house(t)
        path(t, [(25, 22), (25, 23), (24, 25), (23, 27)])
        stone_lantern(t, 22, 22)
        stone_lantern(t, 34, 25)
        for deg in (-120, -60, 50, 120, -175):
            steam(t, 13, 17, 8, 6, 0.8, deg)
    else:
        ledge(t, 15, 18, 12, 22, G + 1)  # shelf between the big pool and the pavilion basin
        pool(t, 10, 17, 6, 5, 0.8, G, 2)
        melt(t, 10, 17, 6, 5, 7)
        deck(t, 4, 18, 16, 18, piles=[(5, 16), (5, 18), (8, 16), (8, 18), (11, 16), (11, 18)])
        bank(t, 4, 16, 18)
        torii(t, 1, 14, 20)
        pavilion(t)
        path(t, [(3, 21), (3, 22), (2, 24), (2, 25), (1, 27)])
        stone_lantern(t, 17, 25)
        tree(t, 17, 8)
        for deg in (-120, -60, 20, 100, 160):
            steam(t, 10, 17, 6, 5, 0.8, deg)
    foundation(t)
    return t
