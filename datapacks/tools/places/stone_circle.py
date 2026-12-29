"""Stone circle: mossy megaliths with lintels round a sunken dig site, brushable sand and gravel."""
import math

from gen_structures import Template, item, table

G = 4          # ground layer; the terrace is one lower, the pit floor two lower; the fill reaches y=0
C = 22.5       # centre of the 44 x 44 template; cell (22, 22) is centred on it
PIT = 4.2      # radius of the sunken dig site (about 8 across)
TERRACE = 3.0  # inside this radius the floor is two below the ground, between it and PIT one below
FLOWERS = ["dandelion", "cornflower", "azure_bluet", "oxeye_daisy", "pink_tulip", "allium", "lily_of_the_valley", "poppy"]
STONES = {"mossy_cobblestone", "stone", "andesite", "tuff", "stone_bricks", "cobblestone"}
SIDES = {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}

PLACE = {
    "biomes": ["plains", "sunflower_plains", "meadow", "flower_forest", "cherry_grove"],
    "ground": G,
    "adaptation": "none",  # the dig site is sunk, so the terrain must not be moulded over it
    "spacing": 34,
    "separation": 12,
    "variants": 2,
    "rules": [("cobblestone", 0.3, "mossy_cobblestone"), ("stone_bricks", 0.25, "mossy_stone_bricks")],
    "loot": {
        "archaeology/stone_circle": table("archaeology", (1, [
            item("archer_pottery_sherd", 2), item("miner_pottery_sherd", 2), item("prize_pottery_sherd", 2),
            item("heart_pottery_sherd", 2), item("emerald", 3), item("brush", 2), item("yellow_dye", 2),
            item("light_blue_dye", 2), item("pink_dye", 1), item("candle", 1)])),
        "chests/stone_circle_cache": table("chest", ((2, 4), [
            item("brush", 3), item("candle", 4, 2, 4), item("bread", 5, 2, 4), item("torch", 4, 4, 8),
            item("amethyst_shard", 3, 1, 3), item("yellow_dye", 2, 1, 3), item("emerald", 1)])),
    },
    "soil": "grass_block",
    "look": "meadow",
}


def boundary(variant, a):
    """Irregular edge of the built area at angle a. Outside it the terrain keeps its shape (nothing is set)."""
    base = 17.5 if variant == 1 else 15.5
    return base + 1.1 * math.sin(3 * a + 0.7) + 0.7 * math.sin(5 * a + 2.0)


def pit_edge(a, r):
    """Stepped, irregular radius of the dig site at angle a."""
    return r + 0.4 * math.sin(4 * a) + 0.2 * math.sin(9 * a + 1.0)


def arc(n, gap=math.pi / 3):
    """Angles of n stones on a circle, open on the south side (+z) where the path comes in."""
    return [math.pi / 2 + gap / 2 + k * (2 * math.pi - gap) / (n - 1) for k in range(n)]


def cells_across(px, pz, rx, rz, a_max, b_max):
    """Cells whose centres lie within a_max along (rx, rz) and b_max across it, round (px, pz)."""
    for x in range(int(px) - 5, int(px) + 6):
        for z in range(int(pz) - 5, int(pz) + 6):
            dx, dz = x + 0.5 - px, z + 0.5 - pz
            if abs(dx * rx + dz * rz) <= a_max and abs(dz * rx - dx * rz) <= b_max:
                yield x, z


def monolith(t, mats, px, pz, ang, h, lean=0, cut=0):
    """One slab, 2 thick, 4 wide at the foot and 2 wide at the top, the top slanted (the far side a block
    lower). lean moves the whole slab outwards by one block every 3-4 layers; cut takes the top off the far side."""
    rx, rz = math.cos(ang), math.sin(ang)
    mossy, body = mats
    for y in range(G + 1, G + h + 1):
        k = (y - G) / h
        shift = round((y - G) / 3.5) * lean
        ox, oz = px + rx * shift, pz + rz * shift
        for x, z in cells_across(ox, oz, rx, rz, 1.0, 1.6 - 0.6 * k * k):
            side = (x + 0.5 - ox) * -rz + (z + 0.5 - oz) * rx
            if y > G + h - (1 if side > 0 else 0) or (cut and side > 0 and y > G + h - cut):
                continue
            t.set(x, y, z, (mossy if y <= G + 2 or side > 0 else body)())  # mossy foot and one side


def fallen_stone(t, mats, px, pz, ang, length):
    """Lying on the ground, pointing outwards from its base."""
    rx, rz = math.cos(ang), math.sin(ang)
    mx, mz = px + rx * length / 2, pz + rz * length / 2
    for x, z in cells_across(mx, mz, rx, rz, length / 2, 1.6):
        t.set(x, G + 1, z, mats[0]())
    for x, z in cells_across(mx, mz, rx, rz, length / 2 - 1.5, 1.0):  # a hump where it is thicker
        t.set(x, G + 2, z, mats[0]())


def lintel(t, body, a, b, y):
    """Beam 2 thick and 2 high across the gap, resting on both tops and overhanging a little."""
    d = math.dist(a, b)
    ux, uz = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    vx, vz = -uz, ux
    n = int(d * 2) + 2
    for i in range(n + 1):
        s = -0.7 + (d + 1.4) * i / n
        cx, cz = a[0] + ux * s, a[1] + uz * s
        for o in (-0.6, 0.6):
            x, z = int(cx + vx * o), int(cz + vz * o)
            for yy in (y, y + 1):
                t.set(x, yy, z, body())


def ring(t, mats, R, n, h, lean, cut, fallen, pairs):
    """One circle of standing stones. pairs = neighbours that carry a lintel (same height)."""
    centres = []
    for i, a in enumerate(arc(n)):
        px, pz = C + R * math.cos(a), C + R * math.sin(a)
        centres.append((px, pz))
        if i in fallen:
            fallen_stone(t, mats, px, pz, a, 5)
        else:
            monolith(t, mats, px, pz, a, h[i], lean.get(i, 0), cut.get(i, 0))
    for i, j in pairs:
        lintel(t, mats[1], centres[i], centres[j], G + h[i] + 1)


def lichen(t, x, y, z, side):
    faces = {s: str(s == side).lower() for s in ("up", "down", "north", "south", "east", "west")}
    t.set(x, y, z, "glow_lichen[" + ",".join(f"{k}={v}" for k, v in {**faces, "waterlogged": "false"}.items()) + "]")


def drifts(t, variant, n):
    """Flowers in drifts: two kinds per patch, thinning out at the edges, only on grass."""
    rng = t.rng
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(PIT + 2.5, boundary(variant, a) - 3)
        cx, cz = C + r * math.cos(a), C + r * math.sin(a)
        pair = rng.sample(FLOWERS, 2)
        reach = rng.uniform(1.8, 2.8)
        for x in range(int(cx) - 3, int(cx) + 4):
            for z in range(int(cz) - 3, int(cz) + 4):
                d = math.hypot(x + 0.5 - cx, z + 0.5 - cz)
                if d < reach and t.get(x, G, z) == "grass_block" and t.free(x, G + 1, z) and t.chance(0.8 - 0.3 * d / reach):
                    t.set(x, G + 1, z, rng.choice(pair))


def build(variant, seed):
    t = Template(44, 20, 44, seed)
    rng = t.rng
    base = t.mix("cobblestone", 3, "mossy_cobblestone", 2, "stone", 1, "dirt", 2)
    fill = t.mix("dirt", 4, "coarse_dirt", 2, "gravel", 1, "stone", 1)

    # Built area with an irregular edge: filled down to y=0 (no stone floats on a dip),
    # air above where the terrain could be in the way; outside it nothing is set
    for x in range(44):
        for z in range(44):
            a = math.atan2(z + 0.5 - C, x + 0.5 - C)
            r = math.hypot(x + 0.5 - C, z + 0.5 - C)
            if r >= boundary(variant, a):
                continue
            t.box(x, 0, z, x, 1, z, base)
            t.box(x, 2, z, x, G - 1, z, fill)
            t.box(x, G + 1, z, x, G + 4, z, "air")
            if r > boundary(variant, a) - 3:  # the rim fades into the terrain
                ground = t.mix("grass_block", 6, "moss_block", 2, "coarse_dirt", 1, "dirt", 1)
            else:
                ground = t.mix("grass_block", 9, "moss_block", 3, "coarse_dirt", 0.3)
            t.set(x, G, z, ground())

    # Sunken dig site: a stepped pit, a terrace one lower than the ground, a floor two lower
    for x in range(44):
        for z in range(44):
            a = math.atan2(z + 0.5 - C, x + 0.5 - C)
            r = math.hypot(x + 0.5 - C, z + 0.5 - C)
            if r < pit_edge(a, PIT):
                t.box(x, G, z, x, G + 4, z, "air")
                if r < pit_edge(a, TERRACE):
                    t.box(x, G - 1, z, x, G - 1, z, "air")
                    t.set(x, G - 2, z, t.mix("sand", 4, "gravel", 1)())
                else:
                    t.set(x, G - 1, z, t.mix("sand", 4, "gravel", 1)())

    # Worn path from the south into the pit. Variant 1: straight, 2-3 wide, ragged edges.
    # Variant 2: a thin spiral with gaps, so it looks trodden and not drawn.
    if variant == 1:
        for z in range(27, int(C + boundary(1, math.pi / 2)) - 1):
            for x in (21, 22, 23):
                if x == 22 or t.chance(0.55):
                    t.set(x, G, z, "dirt_path")
    else:
        steps = 300
        for i in range(steps + 1):
            s = i / steps
            r = (boundary(2, math.pi / 2) - 1) - s * (boundary(2, math.pi / 2) - 1 - (PIT + 0.5))
            ang = math.pi / 2 + 4 * math.pi * s
            x, z = int(C + r * math.cos(ang)), int(C + r * math.sin(ang))
            if t.chance(0.7):
                t.set(x, G, z, "dirt_path")

    # Standing stones
    mats = (t.mix("mossy_cobblestone", 6, "stone", 1, "cobblestone", 1),
            t.mix("stone", 4, "andesite", 3, "tuff", 2, "stone_bricks", 0.5))
    if variant == 1:
        h = [rng.randint(6, 9) for _ in range(11)]
        for i, j in ((0, 1), (2, 3), (5, 6), (8, 9)):
            h[i] = h[j] = 8
        ring(t, mats, 11.5, 11, h, {7: 1}, {10: 3}, {4}, [(0, 1), (2, 3), (5, 6), (8, 9)])
    else:
        ring(t, mats, 7.2, 6, [rng.randint(3, 5) for _ in range(6)], {1: 1}, {4: 2}, set(), [])
        h = [rng.randint(4, 7) for _ in range(9)]
        h[3] = h[4] = 6
        ring(t, mats, 10.5, 9, h, {5: -1}, {1: 3, 7: 2}, {2, 6}, [(3, 4)])

    # Pit: stairs from the path down onto the terrace and into the floor, altar with a candle in the middle
    t.set(22, G - 1, 26, "mossy_cobblestone_stairs[facing=south,half=bottom]")
    t.set(22, G - 2, 25, "mossy_cobblestone_stairs[facing=south,half=bottom]")
    t.box(22, G - 2, 22, 22, G - 1, 22, "chiseled_stone_bricks")
    t.set(22, G, 22, "candle[candles=4,lit=true,waterlogged=false]")
    edge = [(x, z) for x in range(44) for z in range(44) if
            2.6 < math.hypot(x + 0.5 - C, z + 0.5 - C) < pit_edge(math.atan2(z + 0.5 - C, x + 0.5 - C), PIT) - 0.3
            and t.get(x, G - 1, z) in ("sand", "gravel")]
    floor = [(x, z) for x in range(44) for z in range(44) if
             1.2 < math.hypot(x + 0.5 - C, z + 0.5 - C) < 2.4 and t.get(x, G - 2, z) in ("sand", "gravel")
             and (x, z) != (22, 25)]
    count = 7 if variant == 1 else 8
    picks = rng.sample(floor, 3) + rng.sample(edge, count - 3)
    for i, (x, z) in enumerate(picks):
        y = G - 2 if i < 3 else G - 1
        block = "suspicious_sand" if i in (0, 1, 2, 3, 4) else "suspicious_gravel"
        t.set(x, y, z, f"{block}[dusted=0]",
              {"id": "minecraft:brushable_block", "LootTable": "places:archaeology/stone_circle"})

    # Chest with the brush, just inside the ring
    t.chest(27, G + 1, 24, "west", "stone_circle_cache")

    # Flowers in drifts, a few moss carpets, glow lichen and amethyst on the stones
    drifts(t, variant, 12 if variant == 1 else 15)
    for x in range(44):
        for z in range(44):
            if t.free(x, G + 1, z) and t.get(x, G, z) in ("grass_block", "moss_block") and t.chance(0.12):
                t.set(x, G + 1, z, "moss_carpet")
    for (x, y, z), (name, _, _) in list(t.b.items()):
        if name not in STONES:
            continue
        dx, dz = C - (x + 0.5), C - (z + 0.5)  # the side that looks at the centre
        e = (1 if dx > 0 else -1, 0) if abs(dx) > abs(dz) else (0, 1 if dz > 0 else -1)
        if G + 2 <= y <= G + 7 and t.chance(0.05) and t.free(x + e[0], y, z + e[1]):
            lichen(t, x + e[0], y, z + e[1], SIDES[(-e[0], -e[1])])
        if y >= G + 5 and t.free(x, y + 1, z):
            if t.chance(0.25):
                t.set(x, y + 1, z, "moss_carpet")
            elif t.chance(0.04):
                t.set(x, y + 1, z, "small_amethyst_bud[facing=up,waterlogged=false]")
    return t
