"""Writes the generated files of the wheel data pack (the events and the turning wheel).

Run from the repo root: python -I datapacks/tools/gen_wheel.py datapacks/wheel
Add an event: one row in EVENTS and its icon in ICONS. The clock and helpers (scatter, hop, swap, ...) are hand-written.
"""
import json
import math
import shutil
import sys
from pathlib import Path

GOOD, BAD, ODD = "green", "red", "light_purple"


def effect(name, level=0, seconds=60, hide="true"):
    return f"effect give @s minecraft:{name} {seconds} {level} {hide}"


def mobs(count, nbt, then=()):
    """Entities around the player; they carry wheel.temp and vanish when the event ends."""
    kind, _, data = nbt.partition(" ")
    data = data[1:-1]
    summon = f'summon minecraft:{kind} ~ ~ ~ {{Tags: ["wheel.temp", "wheel.new"], {data}}}'
    return [*[summon] * count, "function wheel:scatter", *then]


SLOW_FALL = 'active_effects: [{id: "minecraft:slow_falling", duration: 400, amplifier: 0, show_particles: false}]'
# explosion_power / ExplosionRadius 0: no block is ever damaged. wheel:fuse deals the creeper's damage itself.
CREEPER = ('creeper {PersistenceRequired: true, ExplosionRadius: 0b, ' + SLOW_FALL
           + ', Passengers: [{id: "minecraft:marker", Tags: ["wheel.temp", "wheel.fuse"]}]}')

# id, colour, English name + text, German name + text, seconds (0 = happens at once), then optionally
# start / second / finish: commands as and at every player; attr: (attribute, value, operation) while it lasts
EVENTS = [
    ("diamonds", GOOD, "Diamonds!", "Three diamonds for everybody.", "Diamanten!", "Drei Diamanten für jeden.", 0,
     {"start": ["give @s minecraft:diamond 3"]}),
    ("feast", GOOD, "Golden feast", "Golden carrots and golden apples.", "Goldenes Festmahl", "Goldene Karotten und goldene Äpfel.", 0,
     {"start": ["give @s minecraft:golden_carrot 8", "give @s minecraft:golden_apple 2"]}),
    ("gift", GOOD, "Mystery gift", "Something useful, maybe.", "Wundertüte", "Etwas Nützliches, vielleicht.", 0,
     {"start": ["loot give @s loot wheel:gift", "loot give @s loot wheel:gift"]}),
    ("brain", GOOD, "Brain boost", "Ten levels for everybody.", "Geistesblitz", "Zehn Level für jeden.", 0,
     {"start": ["experience add @s 10 levels"]}),
    ("turbo", GOOD, "Turbo", "You run and mine much faster.", "Turbo", "Ihr lauft und grabt viel schneller.", 60,
     {"start": [effect("speed", 2), effect("haste", 2)]}),
    ("wind", GOOD, "Second wind", "Regeneration and extra hearts.", "Zweite Luft", "Regeneration und Extraherzen.", 60,
     {"start": [effect("regeneration", 1), effect("absorption", 2)]}),
    ("hero", GOOD, "Superhero", "Strong, tough and fireproof.", "Superheld", "Stark, zäh und feuerfest.", 60,
     {"start": [effect("strength", 1), effect("resistance", 1), effect("fire_resistance")]}),
    ("arms", GOOD, "Inspector's arms", "You reach much farther.", "Gummiarme", "Ihr reicht viel weiter.", 60,
     {"attr": [("block_interaction_range", 5, "add_value"), ("entity_interaction_range", 3, "add_value")]}),
    ("radar", GOOD, "Radar", "Mobs around you glow through walls.", "Radar", "Mobs in der Nähe leuchten durch Wände.", 60,
     {"start": ["effect give @e[type=!minecraft:player, distance=..48] minecraft:glowing 60 0 true"]}),
    ("moon", GOOD, "Moon landing", "Hardly any gravity.", "Mondlandung", "Kaum noch Schwerkraft.", 60,
     {"attr": [("gravity", -0.8, "add_multiplied_total"), ("safe_fall_distance", 30, "add_value")],
      "finish": [effect("slow_falling", 0, 10)]}),
    ("chickens", GOOD, "Chicken rain", "Cluck.", "Hühnerregen", "Gack.", 60, {"start": mobs(8, "chicken {}", ["function wheel:rain"])}),
    ("bouncy", ODD, "Bouncy castle", "The floor is rubber, falls do not hurt.", "Hüpfburg", "Der Boden ist aus Gummi, Fallen tut nicht weh.", 45,
     {"attr": [("bounciness", 0.8, "add_value"), ("fall_damage_multiplier", -1, "add_multiplied_total")]}),
    ("tiny", ODD, "Ant colony", "Everybody is tiny.", "Ameisenstaat", "Alle sind winzig.", 60,
     {"attr": [("scale", -0.7, "add_multiplied_total")]}),
    ("swap", ODD, "Musical chairs", "Everybody swaps places.", "Reise nach Jerusalem", "Alle tauschen die Plätze.", 0, {}),
    ("tnt", ODD, "TNT!", "Run! (Or don't.)", "TNT!", "Lauft! (Oder auch nicht.)", 10,
     {"start": mobs(4, "tnt {fuse: 80, explosion_power: 0f}", ["playsound minecraft:entity.tnt.primed master @s ~ ~ ~ 1 1"])}),
    ("creepers", BAD, "Creeper rain", "Look up!", "Creeper-Regen", "Schaut nach oben!", 60,
     {"start": mobs(3, CREEPER, ["function wheel:rain"])}),
    ("spiders", BAD, "Spider party", "Eight legs times four.", "Spinnenparty", "Acht Beine mal vier.", 60,
     {"start": mobs(4, "spider {PersistenceRequired: true}")}),
    ("anvils", BAD, "Anvil weather", "Do not stand still!", "Ambosswetter", "Bloß nicht stehen bleiben!", 20,
     {"second": ["function wheel:anvil"]}),
    ("blackout", BAD, "Blackout", "Who turned off the light?", "Stromausfall", "Wer hat das Licht ausgemacht?", 40,
     {"start": [effect("darkness", 0, 40), effect("blindness", 0, 40)]}),
    ("flicker", BAD, "Hiccup in space", "You blink around every ten seconds.", "Raumstolpern", "Alle zehn Sekunden landet ihr woanders.", 30,
     {"start": ["function wheel:hop"], "second": ["execute if score #ten wheel.tmp matches 0 run function wheel:hop"]}),
    ("dizzy", BAD, "Merry-go-round", "Where was I going?", "Karussell", "Wo wollte ich noch mal hin?", 25,
     {"start": [effect("nausea", 0, 25)],
      "second": ["execute store result score #c wheel.tmp run random value 1..3",
                 "execute if score #c wheel.tmp matches 1 run rotate @s ~150 ~"]}),
    ("hunger", BAD, "Rumbling stomach", "Better have a snack with you.", "Magenknurren", "Hoffentlich habt ihr was zu essen dabei.", 30,
     {"start": [effect("hunger", 24, 30)]}),
    ("liftoff", BAD, "Lift-off", "The way down is gentle.", "Abheben", "Runter geht es sanft.", 0,
     # One second of extreme levitation = a catapult, about 55 blocks high; slow falling also takes the fall damage
     {"start": [effect("levitation", 49, 1), effect("slow_falling", 0, 60),
                "particle minecraft:explosion_emitter ~ ~ ~", "particle minecraft:campfire_cosy_smoke ~ ~ ~ 0.6 0.2 0.6 0.05 40",
                "playsound minecraft:entity.generic.explode master @s ~ ~ ~ 1 1.2",
                "playsound minecraft:entity.firework_rocket.launch master @s ~ ~ ~ 1 0.7"]}),
    ("jackpot", GOOD, "JACKPOT!", "Netherite and an enchanted golden apple!", "JACKPOT!", "Netherit und ein verzauberter goldener Apfel!", 0,
     {"start": ["give @s minecraft:netherite_ingot 1", "give @s minecraft:enchanted_golden_apple 1",
                "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1",
                "particle minecraft:totem_of_undying ~ ~1 ~ 0.5 0.8 0.5 0.5 80"]}),
    ("totem", GOOD, "Second chance", "A totem of undying for everybody.", "Zweite Chance", "Ein Totem der Unsterblichkeit für jeden.", 0,
     {"start": ["give @s minecraft:totem_of_undying 1"]}),
    ("spa", GOOD, "Spa day", "Healed and full.", "Wellness-Tag", "Geheilt und satt.", 0,
     {"start": [effect("instant_health", 4, 1), effect("saturation", 9, 1), "particle minecraft:heart ~ ~1 ~ 0.6 0.6 0.6 0 12"]}),
    ("treasure", GOOD, "Treasure rain", "Grab it before it is gone!", "Schatzregen", "Schnell einsammeln, gleich ist alles weg!", 40,
     {"start": [*mobs(6, 'item {Item: {id: "minecraft:gold_ingot", count: 2}}'), *mobs(3, 'item {Item: {id: "minecraft:emerald", count: 2}}'),
                *mobs(1, 'item {Item: {id: "minecraft:diamond", count: 1}}', ["function wheel:rain"])]}),
    ("bottles", GOOD, "Wisdom rain", "Experience falls from the sky.", "Weisheitsregen", "Erfahrung fällt vom Himmel.", 20,
     {"start": mobs(12, "experience_bottle {}", ["function wheel:rain"])}),
    ("magnet", GOOD, "Magnet", "Items nearby come to you.", "Magnet", "Gegenstände in der Nähe kommen zu euch.", 60,
     {"second": ["tp @e[type=minecraft:item, distance=..16] @s"]}),
    ("golem", GOOD, "Bodyguard", "An iron golem looks after you.", "Leibwächter", "Ein Eisengolem passt auf euch auf.", 60,
     {"start": mobs(1, "iron_golem {PlayerCreated: true}")}),
    ("market", GOOD, "Flea market", "Everything must go in one minute!", "Flohmarkt", "In einer Minute ist alles weg!", 60,
     {"start": mobs(1, "wandering_trader {Offers: {Recipes: [" + ", ".join(
         f'{{buy: {{id: "minecraft:{a}", count: {n}}}, sell: {{id: "minecraft:{b}", count: {m}}}, maxUses: 3}}' for a, n, b, m in (
             ("dirt", 32, "bread", 8), ("cobblestone", 32, "iron_ingot", 4), ("rotten_flesh", 8, "emerald", 2),
             ("iron_ingot", 8, "ender_pearl", 2), ("gold_ingot", 8, "blaze_rod", 1))) + "]}}")}),
    ("springs", GOOD, "Kangaroo", "You jump over houses.", "Känguru", "Ihr springt über Häuser.", 60,
     {"attr": [("jump_strength", 0.6, "add_value"), ("safe_fall_distance", 20, "add_value")]}),
    ("boots", GOOD, "Seven-league boots", "Two blocks high? Just walk up.", "Siebenmeilenstiefel", "Zwei Blöcke hoch? Einfach drüberlaufen.", 60,
     {"attr": [("step_height", 1.5, "add_value"), ("movement_speed", 0.4, "add_multiplied_total")]}),
    ("ghost", GOOD, "Invisibility cloak", "Now you see me, now you don't.", "Tarnkappe", "Eben war ich doch noch da?", 60,
     {"start": [effect("invisibility")]}),
    ("blank", ODD, "Blank", "Nothing happens. At all.", "Niete", "Es passiert nichts. Gar nichts.", 0,
     {"start": ["playsound minecraft:entity.villager.no master @s ~ ~ ~ 1 0.8"]}),
    ("again", ODD, "Free spin", "The wheel spins again at once!", "Freispiel", "Das Rad dreht sich gleich noch mal!", 0, {}),
    ("pets", ODD, "Cats and dogs", "That is how it rains today.", "Hunde und Katzen", "So regnet es heute.", 60,
     {"start": [*mobs(4, "cat {Invulnerable: true, " + SLOW_FALL + "}"), *mobs(3, "wolf {Invulnerable: true, " + SLOW_FALL + "}", ["function wheel:rain"])]}),
    ("disco", ODD, "Disco", "Shake it!", "Disco", "Tanzt!", 40,
     {"start": mobs(5, 'sheep {CustomName: "jeb_"}'),
      "second": ["particle minecraft:note ~ ~1.5 ~ 3 1 3 1 25", "execute store result score #c wheel.tmp run random value 1..3",
                 *[f"execute if score #c wheel.tmp matches {n} run playsound minecraft:block.note_block.{sound} master @s ~ ~ ~ 1 {pitch}"
                   for n, sound, pitch in ((1, "bit", 1), (2, "bit", 1.335), (3, "pling", 1.498))],
                 "playsound minecraft:block.note_block.basedrum master @s ~ ~ ~ 1 1"]}),
    ("hug", ODD, "Group hug", "Everybody to one place!", "Gruppenkuscheln", "Alle an einen Ort!", 0, {}),
    ("hiccups", ODD, "Hiccups", "Hic!", "Schluckauf", "Hicks!", 40,
     {"second": ["execute store result score #c wheel.tmp run random value 1..4",
                 "execute if score #c wheel.tmp matches 1 run " + effect("levitation", 4, 1),
                 "execute if score #c wheel.tmp matches 1 run playsound minecraft:entity.player.burp master @a ~ ~ ~ 1 1.8"],
      "attr": [("safe_fall_distance", 12, "add_value")]}),
    ("jockeys", BAD, "Chicken riders", "Small, fast and angry.", "Hühnerreiter", "Klein, schnell und wütend.", 60,
     {"start": mobs(2, 'chicken {Passengers: [{id: "minecraft:husk", IsBaby: true, PersistenceRequired: true, Tags: ["wheel.temp"]}]}')}),
    ("vexes", BAD, "Pests", "They come through the wall.", "Plagegeister", "Die kommen durch die Wand.", 30, {"start": mobs(2, "vex {}")}),
    ("arrows", BAD, "Arrow rain", "A roof would be nice now.", "Pfeilregen", "Ein Dach wäre jetzt schön.", 15,
     {"second": mobs(5, "arrow {pickup: 0b}", ["function wheel:rain"])}),
    ("lead", BAD, "Lead boots", "Jumping? Not today.", "Bleischuhe", "Springen? Heute nicht.", 45,
     {"attr": [("gravity", 1, "add_multiplied_total"), ("movement_speed", -0.3, "add_multiplied_total")]}),
    ("honey", BAD, "Honey", "Everything is so sticky.", "Honig", "Alles klebt so.", 40,
     {"start": [effect("slowness", 1, 40), effect("mining_fatigue", 0, 40)]}),
    ("glass", BAD, "Made of glass", "Only half your hearts.", "Aus Glas", "Nur noch halb so viele Herzen.", 60,
     {"attr": [("max_health", -0.5, "add_multiplied_total")]}),
    ("alarm", BAD, "Do not move", "Something is listening.", "Nicht bewegen", "Irgendetwas lauscht.", 20,
     # Every player rolls #real, the last one counts for all: 1 = this time it is no joke (wheel:listen)
     {"start": ["execute store result score #real wheel.tmp run random value 1..3", "scoreboard players reset * wheel.x",
                "scoreboard players reset * wheel.hit", effect("darkness", 0, 20), "playsound minecraft:entity.warden.emerge master @s ~ ~ ~ 1 1"],
      "second": ["playsound minecraft:entity.warden.heartbeat master @s ~ ~ ~ 1 1",
                 "execute if score #ten wheel.tmp matches 0 run playsound minecraft:entity.warden.nearby_closest master @s ^ ^ ^-4 1 1",
                 "execute if score #real wheel.tmp matches 1 run function wheel:listen"],
      "finish": ['execute if score #real wheel.tmp matches 1 run return run function wheel:listen_end',
                 'tellraw @s[scores={lang.de=0}] {text: "Just kidding, there was nothing.", color: "gray"}',
                 'tellraw @s[scores={lang.de=1}] {text: "Kleiner Scherz, da war gar nichts.", color: "gray"}']}),
    ("mole", GOOD, "Mole", "You dig like a mole and see in the dark.", "Maulwurf", "Ihr grabt wie ein Maulwurf und seht im Dunkeln.", 45,
     {"start": [effect("night_vision", 0, 45)], "attr": [("block_break_speed", 6, "add_value")]}),
    ("snowballs", GOOD, "Snowball fight", "Sixteen snowballs each. Go!", "Schneeballschlacht", "Sechzehn Schneebälle für jeden. Los!", 0,
     {"start": ["give @s minecraft:snowball 16", "particle minecraft:snowflake ~ ~2 ~ 2 1 2 0.05 80"]}),
    ("fireworks", GOOD, "Fireworks", "Happy New Year, whatever the date.", "Feuerwerk", "Frohes neues Jahr, egal welcher Tag ist.", 20,
     {"second": ["function wheel:firework", "function wheel:firework"]}),
    ("horse", GOOD, "Horsepower", "A saddled horse, for one minute.", "Pferdestärken", "Ein gesatteltes Pferd, für eine Minute.", 60,
     {"start": mobs(1, 'horse {Tame: true, equipment: {saddle: {id: "minecraft:saddle", count: 1}}, drop_chances: {saddle: 0f}}')}),
    ("slimes", ODD, "Jelly", "Wobble wobble.", "Wackelpudding", "Schwabbel schwabbel.", 60, {"start": mobs(8, "slime {Size: 0}", ["function wheel:rain"])}),
    ("fish", ODD, "Fish rain", "Fresh from the cloud.", "Fischregen", "Frisch aus der Wolke.", 30,
     {"start": [*mobs(3, "cod {}"), *mobs(3, "salmon {}"), *mobs(3, "tropical_fish {}", ["function wheel:rain"])]}),
    ("coin", ODD, "Heads or tails", "Everybody flips a coin: three emeralds or a slap.", "Kopf oder Zahl", "Jeder wirft eine Münze: drei Smaragde oder eine Ohrfeige.", 0,
     {"start": ["function wheel:coin"]}),
    ("alchemy", ODD, "Witch's kitchen", "A new surprise potion every ten seconds.", "Hexenküche", "Alle zehn Sekunden ein neuer Überraschungstrank.", 40,
     {"start": ["function wheel:potion"], "second": ["execute if score #ten wheel.tmp matches 0 run function wheel:potion"]}),
    ("bigbaby", BAD, "Giant baby", "It only wants to play.", "Riesenbaby", "Es will doch nur spielen.", 60,
     {"start": mobs(1, 'husk {IsBaby: true, PersistenceRequired: true, attributes: [{id: "minecraft:scale", base: 3.5}, {id: "minecraft:knockback_resistance", base: 0.8}]}',
                    ["playsound minecraft:entity.zombie.ambient hostile @s ~ ~ ~ 1 0.5"])}),
    ("phantoms", BAD, "Air raid", "They have not slept either.", "Luftangriff", "Die haben auch nicht geschlafen.", 45,
     {"start": mobs(3, "phantom {}", ["function wheel:rain"])}),
    ("floor", BAD, "The floor is lava", "Only wood, wool and leaves are safe!", "Der Boden ist Lava", "Nur Holz, Wolle und Laub sind sicher!", 20,
     {"second": ["execute if score #rest wheel.tmp matches ..15 run function wheel:floor"]}),
]
# More than one player needed
GROUP = ("swap", "hug")
# Item on the wheel
ICONS = {
    "diamonds": "diamond", "feast": "golden_apple", "gift": "bundle", "brain": "enchanted_book", "turbo": "sugar", "wind": "golden_carrot",
    "hero": "netherite_sword", "arms": "piston", "radar": "spyglass", "moon": "end_stone", "chickens": "egg", "bouncy": "slime_block",
    "tiny": "brown_mushroom", "swap": "ender_pearl", "tnt": "tnt", "creepers": "creeper_head", "spiders": "spider_eye", "anvils": "anvil",
    "blackout": "redstone_lamp", "flicker": "chorus_fruit", "dizzy": "compass", "hunger": "rotten_flesh", "liftoff": "firework_rocket",
    "jackpot": "netherite_ingot", "totem": "totem_of_undying", "spa": "glistering_melon_slice", "treasure": "gold_ingot",
    "bottles": "experience_bottle", "magnet": "lodestone", "golem": "carved_pumpkin", "market": "emerald", "springs": "rabbit_foot",
    "boots": "diamond_boots", "ghost": "glass", "blank": "barrier", "again": "clock", "pets": "bone", "disco": "jukebox", "hug": "poppy",
    "hiccups": "pufferfish", "jockeys": "feather", "vexes": "iron_sword", "arrows": "arrow", "lead": "iron_boots", "honey": "honey_block",
    "glass": "glass_bottle", "alarm": "sculk_shrieker",
    "mole": "diamond_shovel", "snowballs": "snowball", "fireworks": "firework_star", "horse": "saddle", "slimes": "slime_ball", "fish": "tropical_fish",
    "coin": "sunflower", "alchemy": "cauldron", "bigbaby": "zombie_head", "phantoms": "phantom_membrane", "floor": "lava_bucket",
}

# The wheel: display entities at one point that turn towards whoever looks (billboard "vertical"), so only their
# transformations place them. x = right, y = up, z = towards the viewer, in blocks. Slot 0 stops under the pointer.
SLOTS = 12
RADIUS = 1.15
SMALL = 0.3  # size in narrow places
GROW, TURN, WIN, SHRINK, LAND = 3, 12, 104, 126, 135  # ticks of a spin
ANGLE = 720  # degrees; whole turns, or slot 0 is not on top
COLORS = ("red", "orange", "yellow", "lime", "green", "cyan", "light_blue", "blue", "purple", "magenta", "pink", "white")
# A slice is one block, sheared to a parallelogram: along its first spoke, and along the rim to the next spoke. What
# sticks out lies under the next slices, as each one leans back a little (fan blades). Minecraft wants the matrix
# as rotation * scale * rotation: singular values of the columns R*(1, 0, 0), R*(cos 30 - 1, sin 30, -0.05), (0, 0, 0.05)
SLICE = ((0.99810, -0.04339, 0.00188, 0.04365),
         (1.16361, 0.57044, 0.04981), (-0.99613, 0.08782, 0.00017, 0.00381))


def quat(degrees):
    return (0, 0, math.sin(math.radians(degrees) / 2), math.cos(math.radians(degrees) / 2))


def times(a, b):
    """Quaternion product: first b, then a."""
    (ax, ay, az, aw), (bx, by, bz, bw) = a, b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def polar(radius, degrees, z):
    return (radius * math.cos(math.radians(degrees)), radius * math.sin(math.radians(degrees)), z)


def nums(values):
    return "[" + ", ".join(f"{round(v, 4) + 0:g}f" for v in values) + "]"


def transformation(size, move, left=(0, 0, 0, 1), scale=(1, 1, 1), right=(0, 0, 0, 1)):
    return (f"{{translation: {nums(v * size for v in move)}, left_rotation: {nums(left)}, "
            f"scale: {nums(v * size for v in scale)}, right_rotation: {nums(right)}}}")


def box(size, center, dims, degrees=0, diamond=None, tilt=0):
    """A block around `center`; diamond = (width, height) factors of a box standing on its corner."""
    if diamond:
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        # The corner of the block is the origin: its middle is straight above, half a diagonal away
        up = diamond[1] * dims[1] * math.sqrt(0.5)
        scale = (dims[0] * diamond[0], dims[1] * diamond[1], dims[2])
        return transformation(size, (center[0] + s * up, center[1] - c * up, center[2] - dims[2] / 2), quat(tilt), scale, quat(45))
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    x, y = dims[0] / 2, dims[1] / 2
    return transformation(size, (center[0] - c * x + s * y, center[1] - s * x - c * y, center[2] - dims[2] / 2), quat(degrees), dims)


def icon(size, slot, angle, scale=0.36):
    """Items look away from the viewer: turned round (right rotation)."""
    at = 360 / SLOTS * slot - angle
    return transformation(size, polar(RADIUS * 0.74, 90 + at, 0.22), quat(at), (scale,) * 3, (0, 1, 0, 0))


def pointer(size, tilt=0):
    return box(size, (0, RADIUS * 1.12, 0.17), (0.2, 0.2, 0.1), diamond=(0.8, 1.5), tilt=tilt)


def turned(tick):
    """Angle of the wheel: fast at first, then slower and slower."""
    part = min(max((tick - TURN) / (WIN - TURN), 0), 1)
    return ANGLE * (1 - (1 - part) ** 2.6)


def slice_rotation(slot, angle):
    return times(quat(90 - 180 / SLOTS + 360 / SLOTS * slot - angle), SLICE[0])


def build(size):
    """Summons one wheel. Everything starts with size 0; wheel:grow then takes the real one from `data`."""
    name = "big" if size == 1 else "small"
    lines = []

    def part(kind, tags, look, shape):
        tag = json.dumps(["wheel.part", *tags])
        lines.append(f'summon minecraft:{kind}_display ~ ~ ~ {{Tags: {tag}, billboard: "vertical", brightness: {{sky: 15, block: 15}}, '
                     f'{look}, transformation: {{translation: [0f, 0f, 0f], left_rotation: [0f, 0f, 0f, 1f], scale: [0f, 0f, 0f], '
                     f'right_rotation: [0f, 0f, 0f, 1f]}}, data: {{shape: {shape}}}}}')

    def block(state, *tags):
        return "block", tags, f'block_state: "minecraft:{state}"'

    step = 360 / SLOTS
    outer = RADIUS * 1.05
    for n in range(SLOTS):
        part(*block("white_concrete", f"wheel.slice{n}"), transformation(size, (0, 0, 0), slice_rotation(n, 0), *SLICE[1:]))
        part("item", [f"wheel.icon{n}", f"wheel.{name}{n}"], 'item_display: "gui", item: {id: "minecraft:stone", count: 1}', icon(size, n, 0))
        # Rim: neighbours differ a little in depth, or their overlapping corners flicker
        part(*block("gold_block"), box(size, polar(outer - 0.06, step * n, 0.02), (0.12, 2 * outer * math.tan(math.pi / SLOTS), 0.14 + n % 2 * 0.01), step * n))
        part(*block("sea_lantern", f"wheel.bulb{n % 2}"), box(size, polar(outer, step * (n + 0.5), 0.05), (0.11, 0.11, 0.17), step * (n + 0.5)))
    part(*block("gold_block", "wheel.hub", f"wheel.{name}"), box(size, (0, 0, 0.06), (0.34, 0.34, 0.16)))
    part(*block("gold_block"), box(size, (0, 0, 0.06), (0.34, 0.34, 0.15), 45))
    part("item", [], 'item_display: "gui", item: {id: "minecraft:nether_star", count: 1}',
         transformation(size, (0, 0, 0.18), scale=(0.34,) * 3, right=(0, 1, 0, 0)))
    part(*block("redstone_block", f"wheel.pointer_{name}"), pointer(size))
    for lang in (0, 1):
        lines.append(f"execute if score @s lang.de matches {lang} run tag @s add wheel.owner")
        part("text", [f"wheel.text{lang}"], 'text: "", shadow: true, background: -1610612736', transformation(size, (0, RADIUS * 1.35, 0.1), scale=(1.1,) * 3))
        lines[-1] = "execute if entity @s[tag=wheel.owner] run " + lines[-1]
        lines.append("tag @s remove wheel.owner")
    return lines


def write_wheel(write):
    for name, size in (("big", 1), ("small", SMALL)):
        write(f"wheel/{name}", ["# As the player whose language counts, at the middle of the wheel", *build(size)])
    write("wheel/fill", ["# Events and colours onto the slices",
                         "data modify storage wheel:tmp colors set value " + json.dumps([f"minecraft:{c}_concrete" for c in COLORS]),
                         f"execute store result score #c wheel.tmp run random value 0..{SLOTS - 1}",
                         "function wheel:turn_colors",
                         *[line for n in range(SLOTS) for line in (
                             f"execute as @e[tag=wheel.slice{n}] run data modify entity @s block_state set from storage wheel:tmp colors[{n}]",
                             f"execute as @e[tag=wheel.icon{n}] run data modify entity @s item set from storage wheel:tmp slots[{n}].item")]])

    def move(tag, ticks, shape):
        return f"execute as @e[tag={tag}] run data merge entity @s {{start_interpolation: 0, interpolation_duration: {ticks}, transformation: {shape}}}"

    def kick(ticks, tilt):
        return [move(f"wheel.pointer_{name}", ticks, pointer(size, tilt)) for name, size in (("big", 1), ("small", SMALL))]

    at = {}
    # The client moves everything smoothly between two frames; near the end longer ones are enough
    frame = TURN
    while frame < WIN:
        until = min(frame + (2 if frame < 50 else 3 if frame < 80 else 4), WIN)
        angle = turned(until)
        lines = []
        for n in range(SLOTS):
            lines.append(move(f"wheel.slice{n}", until - frame, f"{{left_rotation: {nums(slice_rotation(n, angle))}}}"))
            for name, size in (("big", 1), ("small", SMALL)):
                shape = icon(size, n, angle)
                lines.append(move(f"wheel.{name}{n}", until - frame, shape[:shape.index(", scale")] + "}"))
        write(f"wheel/frame{frame}", lines)
        at.setdefault(frame, []).append(f"function wheel:wheel/frame{frame}")
        frame = until
    # A click and the pointer jumps whenever a new slice reaches it
    step = 360 / SLOTS

    def under(tick):
        return int((turned(tick) + step / 2) // step)

    write("wheel/kick", kick(1, -14))
    write("wheel/kick_back", kick(2, 0))
    clicks = [t for t in range(TURN, WIN + 1) if under(t) != under(t - 1)]
    for t in clicks:
        at.setdefault(t, []).append(f"function wheel:click {{slot: {under(t) % SLOTS}, pitch: {1.9 - 0.9 * (t - TURN) / (WIN - TURN):.2f}}}")
        if not {t + 1, t + 2} & set(clicks):
            at.setdefault(t + 2, []).append("function wheel:wheel/kick_back")
    assert under(WIN) % SLOTS == 0
    winner = icon(1, 0, 0, 0.52), icon(SMALL, 0, 0, 0.52)
    write("wheel/winner", ["# The winning item grows", move("wheel.big0", 6, winner[0]), move("wheel.small0", 6, winner[1])])
    at[1] = ["function wheel:begin"]
    at[GROW] = ["function wheel:grow"]
    at.setdefault(WIN, []).append("function wheel:win")
    at[SHRINK] = ["function wheel:shrink"]
    write("spinning", ["# Every tick of a spin: the wheel appears, turns slower and slower, shows the winner and goes",
                       *[f"execute if score #spin wheel.tmp matches {t} run {line}" for t in sorted(at) for line in at[t]],
                       "# The lamps on the rim, faster once it is decided",
                       "scoreboard players operation #c wheel.tmp = #spin wheel.tmp",
                       "scoreboard players operation #c wheel.tmp %= #10 wheel.tmp",
                       "execute if score #c wheel.tmp matches 0 run function wheel:lamps {on: 0, off: 1}",
                       "execute if score #c wheel.tmp matches 5 run function wheel:lamps {on: 1, off: 0}",
                       f"execute if score #spin wheel.tmp matches {WIN}.. if score #c wheel.tmp matches 2 run function wheel:lamps {{on: 1, off: 0}}",
                       f"execute if score #spin wheel.tmp matches {WIN}.. if score #c wheel.tmp matches 7 run function wheel:lamps {{on: 0, off: 1}}",
                       "scoreboard players add #spin wheel.tmp 1",
                       f"execute unless score #spin wheel.tmp matches {LAND}.. run return 0",
                       "scoreboard players operation #r wheel.tmp = #win wheel.tmp",
                       "function wheel:land"])


def main(pack):
    functions = pack / "data/wheel/function"
    for part in ("start", "second", "finish", "event", "wheel"):
        shutil.rmtree(functions / part, ignore_errors=True)

    def write(name, lines):
        path = functions / f"{name}.mcfunction"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(["# Generated by datapacks/tools/gen_wheel.py", *lines]) + "\n",
                        encoding="utf-8", newline="\n")

    ids = [e[0] for e in EVENTS]
    assert len(set(ids)) == len(ids) and all(e[6] <= 60 for e in EVENTS) and set(ICONS) == set(ids)
    keys = ("id", "color", "en", "ent", "de", "det", "seconds")
    write("random", ["# #r = a random event, not the last one, and nothing for groups when alone",
                     f"execute store result score #r wheel.tmp run random value 1..{len(ids)}",
                     "execute if score #r wheel.tmp = #last wheel.tmp run return run function wheel:random",
                     "execute store result score #n wheel.tmp if entity @e[type=minecraft:player, gamemode=!spectator]",
                     *[f"execute if score #r wheel.tmp matches {ids.index(e) + 1} if score #n wheel.tmp matches ..1 run return run function wheel:random"
                       for e in GROUP]])
    # Any step without a common divisor visits every event once: SLOTS different ones
    steps = [n for n in range(2, len(ids) - 1) if math.gcd(n, len(ids)) == 1]
    write("next_slot", ["# The next event for the wheel: #r + #step, around the list",
                        "scoreboard players operation #r wheel.tmp += #step wheel.tmp",
                        f"execute if score #r wheel.tmp matches {len(ids) + 1}.. run scoreboard players remove #r wheel.tmp {len(ids)}"])
    write("random_step", [f"execute store result score #c wheel.tmp run random value 1..{len(steps)}",
                          *[f"execute if score #c wheel.tmp matches {n} run scoreboard players set #step wheel.tmp {step}" for n, step in enumerate(steps, 1)]])
    write("lookup", ["# Event number #r -> storage wheel:tmp e",
                     *[f"execute if score #r wheel.tmp matches {n} run data modify storage wheel:tmp e set value "
                       + json.dumps({**dict(zip(keys, e)), "item": {"id": f"minecraft:{ICONS[e[0]]}", "count": 1}}, ensure_ascii=False) for n, e in enumerate(EVENTS, 1)]])
    attributes = ["# Once per second as every player. Set while the event is on (a death drops modifiers), else",
                  "# removed, also from players who were offline when it ended"]
    for n, (hid, *_, seconds, what) in enumerate(EVENTS, 1):
        assert set(what) <= {"start", "second", "finish", "attr"}
        write(f"event/{hid}", ["# For operators: this event now, without the spin",
                               f"scoreboard players set #r wheel.tmp {n}", "function wheel:land"])
        write(f"start/{hid}", what.get("start", []))
        if seconds:
            write(f"second/{hid}", what.get("second", []))
            write(f"finish/{hid}", what.get("finish", []))
        for name, value, op in what.get("attr", ()):
            attributes += [
                f"execute if score #now wheel.tmp matches {n} run attribute @s minecraft:{name} modifier add wheel:{hid} {value} {op}",
                f"execute unless score #now wheel.tmp matches {n} run attribute @s minecraft:{name} modifier remove wheel:{hid}"]
    write("attributes", attributes)
    for lang, name in ((0, 2), (1, 4)):
        parts = [""]
        for e in EVENTS:
            command = f"function wheel:event/{e[0]}"
            parts.append({"text": f"[{e[name]}] ", "color": e[1],
                          "click_event": {"action": "run_command", "command": command},
                          "hover_event": {"action": "show_text", "value": "/" + command}})
        write("events" if lang == 0 else "events_de",
              (["# For operators: every event as a button", "execute if score @s lang.de matches 1 run return run function wheel:events_de"]
               if lang == 0 else []) + ["tellraw @s " + json.dumps(parts, ensure_ascii=False)])
    write_wheel(write)
    print(len(ids), "events")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
