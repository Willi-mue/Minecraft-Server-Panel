"""Hunting lodge: a log cabin on a fieldstone plinth in the taiga, with porch, chimney, woodpile, smokehouse, target."""
from gen_structures import DIRS, OPP, Template, bed, greenery, item, table

PLACE = {
    "biomes": ["#is_taiga", "grove"],
    "ground": 0,
    "adaptation": "beard_thin",
    "spacing": 34,
    "separation": 12,
    "variants": 2,
    "rules": [("cobblestone", 0.3, "mossy_cobblestone")],
    "loot": {
        "chests/hunting_lodge_cabin": table("chest", ((2, 4), [
            item("arrow", 12, 4, 12), item("bow", 5), item("leather", 8, 1, 4), item("string", 6, 2, 6),
            item("feather", 6, 2, 6), item("flint", 5, 1, 3), item("cooked_beef", 6, 2, 4), item("iron_axe", 2)])),
        "chests/hunting_lodge_stores": table("chest", ((2, 4), [
            item("cooked_cod", 8, 2, 6), item("cooked_salmon", 5, 1, 4), item("dried_kelp", 8, 2, 8),
            item("sweet_berries", 6, 2, 6), item("bread", 8, 1, 3), item("honey_bottle", 3)])),
    },
    "soil": "podzol[snowy=false]",
    "look": "taiga",
}

LOG, STRIP, ROOF, FENCE = "spruce_log", "stripped_spruce_log", "dark_oak_stairs", "spruce_fence"
WALL_STONE = ("cobblestone", 5, "mossy_cobblestone", 2, "andesite", 1, "stone", 1)
W, H, D = 28, 22, 24
DOOR = "spruce_door[facing={f},half={h},hinge=left,open={o},powered=false]"
WARM = "orange_stained_glass_pane"
NOFENCE = "waterlogged=false"


def at(ridge, s, y, r):
    """Cell from slope position s (the roof falls away from it), height y and position r along the ridge."""
    return (r, y, s) if ridge == "x" else (s, y, r)


def sides(ridge):
    """(minus, plus) of the slope axis, and (minus, plus) of the ridge axis."""
    return (("north", "south"), ("west", "east")) if ridge == "x" else (("west", "east"), ("north", "south"))


def put(t, ridge, s, y, r, state):
    t.set(*at(ridge, s, y, r), state)


def roof(t, ridge, s0, s1, r0, r1, y0, fill=True):
    """Gable roof of stairs at 45 degrees. The slope continues two cells past the walls (wide eaves), the ridge is a
    slab, the gables are trimmed with stripped logs. fill=True closes the attic and the ceiling with planks."""
    slope, _ = sides(ridge)
    mid = (s0 + s1) // 2
    rise = lambda s: y0 + min(s - s0, s1 - s)
    for s in range(s0 - 2, s1 + 3):
        for r in range(r0 - 2, r1 + 3):
            y = rise(s)
            if r in (r0 - 2, r1 + 2):  # rake trim: stairs along the slope, upside-down stairs below for a smooth edge
                face = slope[1] if s < mid else slope[0]  # the tall side of a stair points uphill
                if s == mid:
                    put(t, ridge, s, y, r, "spruce_slab[type=top,waterlogged=false]")
                else:
                    put(t, ridge, s, y, r, f"spruce_stairs[facing={face},half=bottom]")
                    put(t, ridge, s, y - 1, r, f"spruce_stairs[facing={OPP[face]},half=top]")
            elif s == mid:
                put(t, ridge, s, y, r, "dark_oak_slab[type=bottom,waterlogged=false]")
            else:
                face = slope[1] if s < mid else slope[0]  # the tall side of a stair points uphill
                put(t, ridge, s, y, r, f"{ROOF}[facing={face},half=bottom]")
            if fill and s0 <= s <= s1 and r0 <= r <= r1:
                for yy in range(y0, y):
                    put(t, ridge, s, yy, r, "white_terracotta" if r in (r0, r1) else "spruce_planks")


def walls(t, ridge, s0, s1, r0, r1, y_lo, top):
    """Horizontal logs, corners crossing: every other course runs one log past the corner on both ends."""
    ridge_axis = "x" if ridge == "x" else "z"
    gable_axis = "z" if ridge == "x" else "x"
    for y in range(y_lo, top + 1):
        out = (y - y_lo) % 2 == 0
        for s in (s0, s1):
            for r in (range(r0 - 1, r1 + 2) if out else range(r0 + 1, r1)):
                put(t, ridge, s, y, r, f"{LOG}[axis={ridge_axis}]")
        for r in (r0, r1):
            for s in (range(s0 + 1, s1) if out else range(s0 - 1, s1 + 2)):
                put(t, ridge, s, y, r, f"{LOG}[axis={gable_axis}]")


def house(t, ridge, s0, s1, r0, r1, top, y_lo=3):
    """Walls, planked floor on y=2, interior air, fieldstone plinth on y=1, roof and eave tails."""
    y0 = top + 1
    for s in range(s0, s1 + 1):
        for r in range(r0, r1 + 1):
            put(t, ridge, s, 2, r, "spruce_planks")
            for y in range(y_lo, y0):
                put(t, ridge, s, y, r, "air")
    for s in range(s0 - 1, s1 + 2):
        for r in range(r0 - 1, r1 + 2):
            if (s0 <= s <= s1 and r0 <= r <= r1) or t.chance(0.5):
                put(t, ridge, s, 1, r, t.mix(*WALL_STONE)())
    walls(t, ridge, s0, s1, r0, r1, y_lo, top)
    roof(t, ridge, s0, s1, r0, r1, y0)
    for r in range(r0 + 1, r1, 2):  # rafter tails under the eave, sticking out past the wall
        put(t, ridge, s0 - 1, top - 1, r, f"{LOG}[axis={'z' if ridge == 'x' else 'x'}]")
        put(t, ridge, s1 + 1, top - 1, r, f"{LOG}[axis={'z' if ridge == 'x' else 'x'}]")


def window(t, x, z, y, out):
    """Warm two-high window in the wall at (x, z): shutters on the outer face, a sill with a flower pot."""
    dx, dz = DIRS[out]
    for yy in (y, y + 1):
        t.set(x, yy, z, WARM)
        for d in (-1, 1):
            t.trapdoor(x + dx + d * abs(dz), yy, z + dz + d * abs(dx), "spruce", out)
    t.set(x + dx, y - 1, z + dz, f"spruce_trapdoor[facing={out},half=top,open=false,powered=false,waterlogged=false]")
    t.set(x + dx, y, z + dz, t.rng.choice(("potted_red_tulip", "potted_fern", "potted_azure_bluet")))


def porch(t, ridge, s1, r0, r1, top):
    """Open porch, four deep: floor on the plinth, posts with knee braces, beam, railing, steps in the middle."""
    slope, _ = sides(ridge)
    edge = s1 + 4
    rs = (r0 + r1) // 2
    for s in range(s1 + 1, edge + 1):
        for r in range(r0 + 1, r1):
            put(t, ridge, s, 1, r, t.mix(*WALL_STONE)())
            put(t, ridge, s, 2, r, "spruce_planks")
    for r in range(r0, r1 + 1):  # slabs at half the pitch of the main roof; its eave below them would cost head room
        put(t, ridge, s1 + 2, top - 1, r, "air")
        for k, (y, half) in enumerate(((top + 1, "bottom"), (top, "top"), (top, "bottom"), (top, "bottom"), (top - 1, "top"))):
            put(t, ridge, s1 + 1 + k, y, r, f"dark_oak_slab[type={half}]")
    for r in (r0 + 1, r1 - 1):  # posts and beam on the front edge, knee braces toward the house
        for y in range(3, top):
            put(t, ridge, edge, y, r, f"{LOG}[axis=y]")
        put(t, ridge, edge - 1, top - 1, r, f"{STRIP}[axis={'x' if ridge == 'x' else 'z'}]")
    for r in range(r0 + 1, r1):
        put(t, ridge, edge, top - 1, r, f"{LOG}[axis={'x' if ridge == 'x' else 'z'}]")
    for r in range(r0 + 2, r1 - 1):  # railing, gap at the steps
        if r != rs and r not in (r0 + 1, r1 - 1):
            put(t, ridge, edge, 3, r, FENCE + f"[{NOFENCE}]")
    for r in (r0 + 3, r1 - 3):
        t.lantern(*at(ridge, s1 + 3, top - 1, r), hanging=True)
    for r in range(r1 - 5, r1 - 2):  # bench for two
        put(t, ridge, s1 + 2, 3, r, "spruce_slab[type=bottom,waterlogged=false]")
    # Steps from the grass to the floor
    put(t, ridge, edge + 1, 1, rs, f"cobblestone_stairs[facing={slope[0]},half=bottom]")
    put(t, ridge, edge, 2, rs, f"spruce_stairs[facing={slope[0]},half=bottom]")


def antler(t, ridge, s, r, top):
    """Antler-like crest over the door: a bone bar on the lintel with two tines."""
    axis = "x" if ridge == "x" else "z"
    for dr in (-1, 0, 1):
        put(t, ridge, s, top - 1, r + dr, f"bone_block[axis={axis}]")
    for dr in (-2, 2):
        put(t, ridge, s, top - 1, r + dr, "bone_block[axis=y]")
        if top >= 6:
            put(t, ridge, s, top - 2, r + dr, "bone_block[axis=y]")


def chimney(t, ridge, s0, s1, r0, r1, y0, side):
    """Stone chimney on the gable: 3 by 3 shaft, a ring of walls around the campfire at the top, slabs as cap."""
    mid, rg = (s0 + s1) // 2, r1 if side > 0 else r0
    ri = rg - side
    c = y0 + (s1 - s0) // 2 + 2  # campfire level, the smoke leaves through the middle of the cap
    stone = t.mix(*WALL_STONE)
    fire = "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]"
    t.set(*at(ridge, mid, 2, ri), "stone_bricks")  # fireplace inside
    t.set(*at(ridge, mid, 3, ri), "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    for s in (mid - 1, mid + 1):
        t.set(*at(ridge, s, 3, ri), "stone_bricks")
    for s in (mid - 1, mid, mid + 1):
        t.set(*at(ridge, s, 5, ri), "stone_bricks")
    for s in (mid - 1, mid, mid + 1):  # breast against the gable
        for y in range(3, y0):
            put(t, ridge, s, y, rg, stone())
    for s in (mid - 1, mid, mid + 1):  # shaft outside the gable, 3 wide, 3 deep
        for r in (rg + side, rg + 2 * side, rg + 3 * side):
            for y in range(0, c):
                shade = "blackstone" if y == c - 1 and t.chance(0.12) else stone()  # soot from the fire
                t.set(*at(ridge, s, y, r), shade)
    ring = [(mid + ds, rg + side * (dr + 2)) for ds in (-1, 0, 1) for dr in (-1, 0, 1) if (ds, dr) != (0, 0)]
    for s, r in ring:
        t.set(*at(ridge, s, c, r), "cobblestone_wall")
        t.set(*at(ridge, s, c + 1, r), "cobblestone_slab[type=bottom,waterlogged=false]")
    t.set(*at(ridge, mid, c, rg + 2 * side), fire)  # campfire in the middle, walls on every side
    t.set(*at(ridge, mid, c + 1, rg + 2 * side), "air")


def lanterns_and_furniture_v1(t):
    rugs(t, 11, 14, 7, 10)
    t.box(9, 3, 9, 10, 3, 10, "spruce_slab[type=top]")
    t.set(8, 3, 9, "spruce_stairs[facing=west,half=bottom]")
    t.set(11, 3, 10, "spruce_stairs[facing=east,half=bottom]")
    bed(t, "brown", 7, 3, 10)
    t.set(6, 3, 5, "crafting_table")
    t.set(6, 3, 7, "smoker[facing=east,lit=false]")
    t.barrel(6, 3, 10, "up", "hunting_lodge_stores")
    t.set(6, 3, 11, "bookshelf")
    t.set(6, 4, 11, "bookshelf")
    t.chest(14, 3, 5, "south", "hunting_lodge_cabin")
    t.set(9, 4, 5, "brown_wool")  # hides hung on the north wall
    t.set(9, 5, 5, "brown_wool")
    t.set(10, 4, 5, "white_wool")
    t.skull(12, 4, 5, "skeleton_wall_skull[facing=south]")
    t.lantern(9, 6, 7, hanging=True)
    t.lantern(13, 6, 10, hanging=True)


def rugs(t, x0, x1, z0, z1):
    """Layered fur rugs on the floor: white, brown and grey carpets in patches."""
    rug = t.mix("white_carpet", 3, "brown_carpet", 3, "light_gray_carpet", 2)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            t.set(x, 3, z, rug())


def ground(t, s0, s1, r0, r1):
    """Podzol and coarse dirt around the house, thinning out with distance, boulders and ferns."""
    cover = t.mix("podzol[snowy=false]", 4, "coarse_dirt", 2, "cobblestone", 1)
    for x in range(W):
        for z in range(D):
            d = max(r0 - x, x - r1, s0 - z, z - s1, 0)
            if 0 < d <= 4 and t.chance(0.85 - 0.2 * d) and (x, 0, z) not in t.b:
                t.set(x, 0, z, cover())
    for _ in range(9):  # boulders in the grass, some covered with moss
        x, z = t.rng.randrange(W), t.rng.randrange(D)
        if (x, 0, z) not in t.b and not (r0 - 3 <= x <= r1 + 3 and s0 - 3 <= z <= s1 + 6):
            t.set(x, 0, z, t.mix("mossy_cobblestone", 1, "andesite", 2)())
    greenery(t, "spruce", 1, 0.3)
    for _ in range(40):  # saplings, moss, a few pumpkins in the grass
        x, z = t.rng.randrange(W), t.rng.randrange(D)
        if t.free(x, 1, z) and t.get(x, 0, z) in ("podzol", "coarse_dirt"):
            t.set(x, 1, z, t.mix("spruce_sapling[stage=0]", 3, "moss_carpet", 3, "pumpkin", 1)())
    for _ in range(4):  # large ferns, two blocks high
        x, z = t.rng.randrange(W), t.rng.randrange(D)
        if t.free(x, 1, z) and t.free(x, 2, z) and t.get(x, 0, z) in ("podzol", "coarse_dirt"):
            t.set(x, 1, z, "large_fern[half=lower]")
            t.set(x, 2, z, "large_fern[half=upper]")


def path(t):
    """Two cells wide, worn into the grass from the steps, one cell wobbles."""
    for z in range(17, D):
        x = 9 + (1 if z > 20 else 0)
        t.set(x, 0, z, "dirt_path")
        t.set(x + 1, 0, z, "dirt_path" if t.chance(0.8) else "coarse_dirt")


def outside(t):
    """Woodpile with log ends, the smokehouse, drying rack, archery target, berries, chopping block."""
    # Woodpile under a small pitched roof, log ends toward the viewer, two kinds of wood
    roof(t, "x", 9, 13, 2, 2, 3, fill=False)
    for x in (1, 2, 3):
        for y in (1, 2):
            for z in range(10, 13):
                put(t, "x", z, y, x, f"{'spruce_log' if (x + y) % 2 else 'dark_oak_log'}[axis=z]")
    # Smokehouse with its own pitched roof, campfire inside, door open, smoke vent in the roof
    t.box(20, 1, 18, 22, 3, 20, "cobblestone")
    t.box(21, 1, 19, 21, 2, 19, "air")
    t.set(21, 1, 19, "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    roof(t, "x", 18, 20, 20, 22, 4)
    t.set(21, 4, 19, "air")
    t.set(21, 5, 19, "air")
    t.set(20, 1, 19, DOOR.format(f="west", h="lower", o="true"))
    t.set(20, 2, 19, DOOR.format(f="west", h="upper", o="true"))
    # Drying rack: posts, a bar, three hides
    for z in (18, 22):
        for y in (1, 2):
            t.set(26, y, z, FENCE)
    for z in range(18, 23):
        t.set(26, 3, z, f"{LOG}[axis=z]")
    for z, hide in ((19, "brown_wool"), (20, "white_wool"), (21, "light_gray_wool")):
        t.set(26, 2, z, hide)
    # Archery target on a post, hay bale behind it
    t.set(1, 1, 20, FENCE)
    t.set(1, 2, 20, "target[power=0]")
    t.set(0, 2, 20, "hay_block[axis=x]")
    t.set(0, 1, 20, "hay_block[axis=y]")
    # Chopping block with logs around
    t.set(5, 1, 19, f"{LOG}[axis=y]")
    t.set(4, 1, 18, f"{LOG}[axis=x]")
    t.set(6, 1, 18, f"{LOG}[axis=x]")
    # Small fenced herb and berry patch
    for x in range(1, 4):
        for z in (14, 16):
            t.set(x, 1, z, FENCE)
    for z in (14, 16):
        t.set(1, 1, z, FENCE)
        t.set(3, 1, z, FENCE)
    t.set(2, 1, 15, "sweet_berry_bush[age=3]")
    t.set(2, 0, 15, "podzol[snowy=false]")
    for x, z in ((12, 19), (16, 21), (7, 20)):
        t.set(x, 0, z, "podzol[snowy=false]")
        t.set(x, 1, z, "sweet_berry_bush[age=3]")


def build(variant, seed):
    t = Template(W, H, D, seed)
    if variant == 1:  # low, long, wide porch
        s0, s1, r0, r1, top = 4, 12, 5, 16, 6
        house(t, "x", s0, s1, r0, r1, top)
        porch(t, "x", s1, r0, r1, top)
        chimney(t, "x", s0, s1, r0, r1, top + 1, side=1)
        lanterns_and_furniture_v1(t)
        for x, z, out in ((8, 4, "north"), (13, 4, "north"), (7, 12, "south"), (13, 12, "south")):
            window(t, x, z, 4, out)
        t.set(10, 3, 12, DOOR.format(f="south", h="lower", o="false"))
        t.set(10, 4, 12, DOOR.format(f="south", h="upper", o="false"))
        antler(t, "x", 12, 10, top)
        for x, z in ((9, 14), (10, 14)):  # woodpile in the porch corner, log ends to the front
            t.set(x, 3, z, f"{LOG}[axis=x]")
            t.set(x, 4, z, f"{LOG}[axis=x]")
    else:  # taller L with a cross gable, loft with balcony
        s0, s1, r0, r1, top = 4, 12, 5, 16, 9
        house(t, "x", s0, s1, r0, r1, top)
        porch(t, "x", s1, r0, r1, 6)
        chimney(t, "x", s0, s1, r0, r1, top + 1, side=-1)
        house(t, "z", 20, 24, 6, 14, 6)  # kitchen wing, its ridge across the main roof
        for z in range(6, 15):  # covered passage between the two blocks
            t.set(17, 2, z, "spruce_planks")
            t.set(18, 2, z, "spruce_planks")
            t.set(19, 2, z, "spruce_planks")
        for x in (16, 20):
            t.set(x, 3, 9, "air")
            t.set(x, 4, 9, "air")
        rugs(t, 11, 14, 7, 10)
        t.box(6, 6, 5, 9, 6, 11, "spruce_planks")  # loft floor
        for z in range(6, 12):
            t.set(9, 7, z, FENCE)
        for y in range(3, 7):
            t.set(10, y, 5, "ladder[facing=south,waterlogged=false]")
        bed(t, "brown", 7, 7, 11)  # two beds on the loft
        bed(t, "white", 6, 7, 8)
        for x, z in ((8, 6), (8, 7)):  # trunk of two trapdoors
            t.set(x, 7, z, "spruce_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]")
        for x, z in ((7, 9), (8, 9), (8, 10)):  # rug on the loft
            t.set(x, 7, z, "brown_carpet")
        t.set(12, 3, 11, "crafting_table")
        t.set(13, 3, 11, "cauldron")
        t.set(14, 3, 11, "smoker[facing=west,lit=false]")
        t.chest(14, 3, 5, "south", "hunting_lodge_cabin")
        t.set(12, 4, 5, "skeleton_wall_skull[facing=south]")
        t.set(8, 4, 5, "brown_wool")
        t.set(8, 5, 5, "white_wool")
        t.lantern(13, 3, 8)
        t.lantern(9, 9, 8, hanging=True)
        window(t, 13, 4, 4, "north")
        window(t, 10, 4, 7, "north")  # loft window on the north wall
        window(t, 16, 9, 7, "east")  # loft window in the east gable
        t.set(10, 3, 12, DOOR.format(f="south", h="lower", o="false"))
        t.set(10, 4, 12, DOOR.format(f="south", h="upper", o="false"))
        antler(t, "x", 12, 10, 6)
        # Outside stairs to the loft balcony on the north wall: open steps on posts, deck at loft floor height
        for x in range(0, 6):
            t.set(x, x + 1, 2, "spruce_stairs[facing=east,half=bottom]")
            for y in range(1, x + 1):
                t.set(x, y, 2, FENCE)
        for x in (6, 7):
            for z in (2, 3):
                t.set(x, 6, z, "spruce_planks")
        t.set(6, 7, 4, DOOR.format(f="north", h="lower", o="false"))
        t.set(6, 8, 4, DOOR.format(f="north", h="upper", o="false"))
        for z in (2, 3):
            t.set(8, 7, z, FENCE)
        t.set(6, 7, 2, FENCE)
        t.set(7, 7, 2, FENCE)
        # Wing: crafting table, smoker, barrel, rug in front of the door, lamp
        t.set(21, 3, 7, "crafting_table")
        t.set(21, 3, 8, "smoker[facing=east,lit=false]")
        t.barrel(23, 3, 7, "up", "hunting_lodge_stores")
        for x, z in ((21, 10), (22, 10)):
            t.set(x, 3, z, "brown_carpet")
        t.lantern(22, 6, 10, hanging=True)
        t.set(24, 4, 9, WARM)
        t.set(24, 5, 9, WARM)
        t.set(22, 4, 6, WARM)
        t.set(22, 5, 6, WARM)
        t.set(22, 3, 14, DOOR.format(f="south", h="lower", o="false"))
        t.set(22, 4, 14, DOOR.format(f="south", h="upper", o="false"))
        t.set(22, 1, 15, "cobblestone_stairs[facing=north,half=bottom]")
        t.set(22, 2, 14, "spruce_planks")
    path(t)
    ground(t, 4, 17, 5, 16)
    outside(t)
    return t
