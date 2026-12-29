"""Writes the server's own advancements (tab "Unser Server") into the packs they belong to.

Run from the repo root, after any other generator: python -I datapacks/tools/gen_advancements.py
Everything lands in data/server/ of each pack, so a pack that is off takes its advancements with it. All packs carry
the same root. Add one: a row in ADVANCEMENTS. Without criteria a hook grants it (HOOKS, called by the pack's functions).
"""
import json
import shutil
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

sys.dont_write_bytecode = True  # gen_handicap is imported
ROOT = Path(__file__).resolve().parent.parent


def load(name):
    spec = spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


HANDICAPS = [row[0] for row in load("gen_handicap").HANDICAPS]
TASK, GOAL, CHALLENGE = "task", "goal", "challenge"
HOOK = {"done": {"trigger": "minecraft:impossible"}}


def entity(**predicate):
    return {"type": "minecraft:entity_properties", "entity": "this",
            "predicate": {f"minecraft:{k}": v for k, v in predicate.items()}}


def crit(trigger, **conditions):
    return {"trigger": f"minecraft:{trigger}", "conditions": conditions}


def one(criterion):
    return {"done": criterion}


def parts(names):
    """One criterion per name, granted by a hook."""
    return {n: {"trigger": "minecraft:impossible"} for n in names}


def has(*items):
    return crit("inventory_changed", items=list(items))


def visit(*structures):
    return crit("location", player=entity(location={"structures": list(structures)}))


def killer(**predicate):
    return crit("entity_killed_player", entity=entity(**predicate))


DAMAGE_TAGS = {}


def death(*types, player=None, scores=None, **damage):
    """The hit that left the player with 0 health (this trigger comes after the damage)."""
    name = types[0]
    DAMAGE_TAGS[name] = [f"minecraft:{t}" for t in types]
    conditions = {"damage": {"type": {"tags": [{"id": f"#server:{name}", "expected": True}]}, **damage}}
    who = entity(nbt="{Health:0.0f}", **(player or {}))
    if scores:
        who = {"type": "minecraft:all_of", "terms": [
            who, {"type": "minecraft:entity_scores", "entity": "this", "scores": scores}]}
    return crit("entity_hurt_player", player=who, **conditions)


def statistic(kind, stat, n):
    return crit("location", player=entity(**{"type_specific/player": {
        "stats": [{"type": f"minecraft:{kind}", "stat": f"minecraft:{stat}", "value": {"min": n}}]}}))


# The attacker stands exactly where the player stands: the player
SELF = {"minecraft:entity_type": "minecraft:player", "minecraft:distance": {"absolute": {"max": 0.01}}}
ELITE = '{Tags:["elite.mob"]}'
NIGHTMARES = 20  # numbers for players with a nightmare; with more players they repeat

DISCS = ["11", "13", "5", "blocks", "bounce", "cat", "chirp", "creator", "creator_music_box", "far", "lava_chicken", "mall",
         "mellohi", "otherside", "pigstep", "precipice", "relic", "stal", "strad", "tears", "wait", "ward"]
HEADS = ["skeleton_skull", "zombie_head", "creeper_head", "piglin_head", "wither_skeleton_skull", "dragon_head"]
HORNS = ["ponder", "sing", "seek", "feel", "admire", "call", "yearn", "dream"]
PROFESSIONS = ["armorer", "butcher", "cartographer", "cleric", "farmer", "fisherman", "fletcher", "leatherworker",
               "librarian", "mason", "shepherd", "toolsmith", "weaponsmith"]
COLORS = ["white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan", "purple",
          "blue", "brown", "green", "red", "black"]
CAMPS = ["bamboo_jungle", "birch_forest", "cherry_grove", "dappled_forest", "flower_forest", "forest", "meadow",
         "old_growth_birch_forest", "old_growth_pine_taiga", "old_growth_spruce_taiga", "pale_garden", "savanna",
         "snowy_taiga", "sparse_jungle", "swamp", "taiga", "windswept_forest", "wooded_badlands"]
RUINS = {"watchtower": ["oak", "acacia", "moss", "sand", "spruce"], "farmhouse": ["oak", "acacia", "moss", "sand", "spruce"],
         "well": ["oak", "acacia", "moss", "sand", "spruce"]}
EVENTS = ["blood_moon", "fog", "double_xp", "golden_harvest", "fishing", "shooting_stars"]

# pack, id, title, text, frame, icon, criteria. The first of a pack (or group, "pack/group") hangs on the root and the
# others on it: two levels below the root is as deep as the client shows advancements nobody has yet.
ADVANCEMENTS = [
    ("harvest", "500", "Bauernregel", "Ernte 500 Pflanzen mit der Hacke", GOAL, "iron_hoe", HOOK),
    ("harvest", "netherite", "Sense und Sinnlichkeit", "Ernte mit einer Netherit-Hacke", TASK, "netherite_hoe", HOOK),
    ("harvest", "wart", "Teufelsacker", "Ernte 100 Netherwarzen mit der Hacke", GOAL, "nether_wart", HOOK),
    ("graves", "own", "Alles noch da!", "Hol deine Sachen aus deinem eigenen Grab", TASK, "chest", HOOK),
    ("graves", "foreign", "Finger weg!", "Versuch, ein fremdes Grab zu öffnen", TASK, "barrier", HOOK),
    ("graves", "three", "Friedhofsgärtner", "Sorge für drei eigene Gräber gleichzeitig", GOAL, "poppy", HOOK),
    ("sit", "50", "Stuhltanz", "Nimm 50-mal auf einem Sitzplatz Platz", TASK, "oak_stairs", HOOK),
    ("sit", "nether", "Heißer Stuhl", "Setz dich im Nether gemütlich hin", TASK, "nether_brick_stairs", HOOK),
    ("sit", "creeper", "Logenplatz", "Setz dich hin, während ein Creeper in der Nähe ist", TASK, "creeper_head", HOOK),
    ("sit", "high", "Balkon mit Aussicht", "Setz dich auf Höhe 300 oder darüber", GOAL, "feather", HOOK),
    ("frames", "25", "Voller Durchblick", "Mach 25 Rahmen unsichtbar", TASK, "glass_pane", HOOK),
    ("deaths", "ten_ways", "Vielseitig begabt", "Stirb auf zehn verschiedene Arten", CHALLENGE, "skeleton_skull", HOOK),
    ("nightly", "kills", "Nachtschicht", "Besiege in einer Nacht die meisten Mobs", TASK, "iron_sword", HOOK),
    ("nightly", "deaths", "Pechvogel der Nacht", "Stirb in einer Nacht am häufigsten", TASK, "bone", HOOK),
    ("nightly", "walk", "Schlafwandler", "Lauf in einer Nacht am weitesten", TASK, "leather_boots", HOOK),
    ("events", "blood_moon", "Rot gesehen", "Überlebe einen Blutmond, ohne zu sterben", GOAL, "redstone", HOOK),
    ("events", "fog", "Stochern im Nebel", "Besiege 10 Mobs in einer Nebelnacht", TASK, "gray_dye", HOOK),
    ("events", "all", "Nachtaktiv", "Erlebe alle sechs Nachtereignisse", CHALLENGE, "clock", parts(EVENTS)),
    ("events", "star", "Sternenfänger", "Heb die Beute einer Sternschnuppe auf", GOAL, "nether_star", HOOK),
    ("events", "blood_50", "Blutrausch", "Besiege 50 Mobs in einem Blutmond", CHALLENGE, "redstone_block", HOOK),
    ("hunt", "point", "Dabei sein ist alles", "Hol deinen ersten Punkt in der Mob-Jagd", TASK, "wooden_sword", HOOK),
    ("hunt", "king", "Jagdkönig", "Gewinne eine Runde der Mob-Jagd", GOAL, "golden_helmet", HOOK),
    ("hunt", "defend", "Schwere Krone", "Verteidige die Wanderkrone", CHALLENGE, "gold_block", HOOK),
    ("hunt", "ten", "Seriensieger", "Gewinne zehn Runden der Mob-Jagd", CHALLENGE, "diamond_sword", HOOK),
    ("elite", "kill", "Doch nicht unkaputtbar", "Besiege einen Elite-Mob", GOAL, "iron_sword", HOOK),
    ("elite", "nightmare", "Ausgeträumt", "Besiege deinen eigenen Albtraum", CHALLENGE, "phantom_membrane",
     ("any", {str(n): crit("player_killed_entity", entity=entity(nbt=f'{{Tags:["server.dream.{n}"]}}'),
                           player={"type": "minecraft:entity_scores", "entity": "this", "scores": {"server.dream": n}})
              for n in range(1, NIGHTMARES + 1)})),
    ("elite", "25", "Elitejäger", "Besiege 25 Elite-Mobs", CHALLENGE, "netherite_sword", HOOK),
    ("elite", "beaten", "Klassenunterschied", "Lass dich von einem Elite-Mob besiegen", TASK, "wither_skeleton_skull",
     one(killer(nbt=ELITE))),
    ("cursed", "wave", "Kleingedrucktes", "Öffne eine verfluchte Truhe und überlebe die Welle", GOAL, "trapped_chest", HOOK),
    ("cursed", "five", "Fluch der Gier", "Öffne fünf verfluchte Truhen", GOAL, "gold_nugget", HOOK),
    ("trader", "head", "Sammlerstück", "Kauf einem fahrenden Händler einen Mob-Kopf ab", GOAL, "zombie_head",
     one(crit("villager_trade", villager=entity(entity_type="minecraft:wandering_trader"),
              item={"items": [f"minecraft:{h}" for h in HEADS]}))),
    ("structures", "ruins", "Ruinenbummler", "Besuche Wachturm, Bauernhof und Brunnen", GOAL, "cracked_stone_bricks",
     {k: visit(*(f"structures:{k}_{v}" for v in vs)) for k, vs in RUINS.items()}),
    ("dungeons", "dungeon", "Kellerkind", "Betritt eines unserer schweren Verliese", GOAL, "mossy_cobblestone",
     one(visit(*(f"structures:dungeon_{k}" for k in ("hard", "frost", "cult", "forge"))))),
    ("dungeons", "nightmare", "Nie wieder schlafen", "Erkämpfe das Siegel des Albtraums in der Albtraum-Festung", CHALLENGE, "vault",
     one(has({"items": "minecraft:ominous_trial_key", "predicates": {"minecraft:custom_data": {"dungeon": "nightmare_throne"}}}))),
    ("run", "win", "Drachentöter-Verein", "Beendet einen Drachen-Run", GOAL, "dragon_egg", HOOK),
    ("run", "record", "Neue Bestzeit", "Stellt einen neuen Rekord im Drachen-Run auf", CHALLENGE, "clock", HOOK),
    ("run", "first_death", "Das ging schnell", "Beende einen Run durch den ersten Tod", TASK, "bone_block", HOOK),
    ("handicap", "lucky", "Glück gehabt", "Werde alle Handicaps auf einmal los", TASK, "rabbit_foot", HOOK),
    ("handicap", "enderman", "Jetzt erst recht", "Besiege einen Enderman mit drei Handicaps gleichzeitig", CHALLENGE,
     "iron_chain", HOOK),
    ("handicap", "all", "Einmal alles, bitte", f"Erlebe alle {len(HANDICAPS)} Handicaps", CHALLENGE, "iron_bars", parts(HANDICAPS)),
    ("onebag", "empty", "Wer war das?!", "Leere durch deinen Tod das Inventar aller", TASK, "bundle", HOOK),
    ("relay", "low", "Fliegender Wechsel", "Übernimm den Staffelstab mit höchstens 3 Herzen", GOAL, "stick", HOOK),
    ("wheel", "jackpot", "Hauptgewinn", "Erlebe den Jackpot am Glücksrad", GOAL, "gold_ingot", HOOK),
    ("wheel", "blank", "Niete", "Erwische das Ereignis, bei dem nichts passiert", TASK, "paper", HOOK),
    ("wheel", "25", "Dauergast", "Erlebe 25 verschiedene Ereignisse am Glücksrad", CHALLENGE, "target", HOOK),
    ("lives", "earn", "Lebensretter", "Verdiene ein neues Leben fürs Team", GOAL, "golden_apple", HOOK),
    ("lives", "last", "Auf dem letzten Loch", "Gewinnt einen Run mit nur einem Leben übrig", CHALLENGE, "totem_of_undying", HOOK),
    ("border", "together", "Kuschelkurs", "Startet zu zweit oder mit mehr Leuten auf 16 Blöcken", TASK, "oak_fence", HOOK),
    ("border", "500", "Grenzerfahrung", "Lasst die Welt auf 500 Blöcke wachsen", CHALLENGE, "filled_map", HOOK),
    ("border", "small", "Platzangst", "Besiegt den Drachen bei höchstens 320 Blöcken Breite", CHALLENGE, "glass", HOOK),

    ("advancements/collect", "wool", "Bunt gemischt", "Trage alle 16 Wollfarben gleichzeitig bei dir", TASK, "magenta_wool",
     one(has(*({"items": f"minecraft:{c}_wool"} for c in COLORS)))),
    ("advancements/collect", "discs", "Plattensammler", "Besitze jede Schallplatte mindestens einmal", CHALLENGE, "jukebox",
     {d: has({"items": f"minecraft:music_disc_{d}"}) for d in DISCS}),
    ("advancements/collect", "heads", "Kopfsache", "Besitze jeden Mob-Kopf mindestens einmal", CHALLENGE, "creeper_head",
     {h: has({"items": f"minecraft:{h}"}) for h in HEADS}),
    ("advancements/collect", "horns", "Blasorchester", "Sammle alle acht Bockshörner", GOAL, "goat_horn",
     {h: has({"items": "minecraft:goat_horn", "components": {"minecraft:instrument": f"minecraft:{h}_goat_horn"}}) for h in HORNS}),
    ("advancements/collect", "villages", "Dorfrundfahrt", "Besuche jede Dorfart", GOAL, "bell",
     {v: visit(f"minecraft:village_{v}") for v in ["plains", "desert", "savanna", "snowy", "taiga"]}),
    ("advancements/collect", "wonders", "Weltwunder",
     "Besuche Wüstenpyramide, Dschungeltempel, Ozeanmonument, Waldanwesen und Antike Stadt", CHALLENGE, "spyglass",
     {s: visit(f"minecraft:{s}") for s in ["desert_pyramid", "jungle_pyramid", "monument", "mansion", "ancient_city"]}),
    ("advancements/collect", "camp", "Campingurlaub", "Schlafe in einem verlassenen Lager", TASK, "campfire",
     one(crit("slept_in_bed", player=entity(location={"structures": [f"minecraft:abandoned_camp_{c}" for c in CAMPS]})))),
    ("advancements/collect", "trades", "Stammkunde", "Handle mit jedem Beruf", GOAL, "emerald",
     {p: crit("villager_trade", villager=entity(nbt=f'{{VillagerData:{{profession:"minecraft:{p}"}}}}')) for p in PROFESSIONS}),
    ("advancements/collect", "fish", "Petri Heil", "Hol 100 Fänge aus dem Wasser", GOAL, "fishing_rod",
     one(statistic("custom", "fish_caught", 100))),

    ("advancements/clumsy", "cactus", "Umarmung mit Folgen", "Stirb an einem Kaktus", TASK, "cactus", one(death("cactus"))),
    ("advancements/clumsy", "berries", "Beerenhunger", "Stirb in einem Süßbeerenstrauch", TASK, "sweet_berries",
     one(death("sweet_berry_bush"))),
    ("advancements/clumsy", "own_arrow", "Eigentor", "Stirb durch deinen eigenen Pfeil", TASK, "arrow",
     one(death("arrow", source_entity=SELF))),
    ("advancements/clumsy", "own_tnt", "Kernschmelze", "Stirb an einer Explosion, die du selbst gezündet hast", GOAL, "tnt",
     one(death("player_explosion", source_entity=SELF))),
    ("advancements/clumsy", "bed", "Schlechtes Bett", "Versuche, im Nether zu schlafen, und bereue es", TASK, "red_bed",
     one(death("bad_respawn_point", player={"location": {"dimension": "minecraft:the_nether"}}))),
    ("advancements/clumsy", "elytra", "Bremsen wird überschätzt", "Flieg mit den Elytren tödlich gegen eine Wand", TASK, "elytra",
     one(death("fly_into_wall"))),
    ("advancements/clumsy", "anvil", "Schwerer Kopf", "Lass dich von einem Amboss erschlagen", TASK, "anvil",
     one(death("falling_anvil"))),
    ("advancements/clumsy", "wall", "Mit dem Kopf durch die Wand", "Ersticke in einem Block", TASK, "sand", one(death("in_wall"))),
    ("advancements/clumsy", "twice", "Direkt nochmal", "Stirb zweimal innerhalb einer Minute", TASK, "repeater", HOOK),

    ("advancements/nature", "magma", "Der Boden war Lava", "Stirb auf einem Magmablock", TASK, "magma_block", one(death("hot_floor"))),
    ("advancements/nature", "lava_10", "Lavaplanscher", "Stirb zehnmal in Lava", CHALLENGE, "lava_bucket", HOOK),
    ("advancements/nature", "fall_10", "Schwerkraft: 10, Du: 0", "Stirb zehnmal durch einen Sturz", GOAL, "feather", HOOK),
    ("advancements/nature", "bucket", "Freiwillige Feuerwehr", "Verbrenne, während du einen Wassereimer dabeihast", GOAL,
     "water_bucket", one(death("on_fire", "in_fire", "campfire", scores={"server.bucket": {"min": 1}}))),
    ("advancements/nature", "fish_drown", "Fisch auf dem Trockenen", "Ertrinke mit einem Fisch im Inventar", TASK, "cod",
     one(death("drown", scores={"server.fish": {"min": 1}}))),
    ("advancements/nature", "starve", "Diät übertrieben", "Verhungere (geht nur auf Schwer)", GOAL, "rotten_flesh",
     one(death("starve"))),
    ("advancements/nature", "freeze", "Tiefkühlkost", "Erfriere im Pulverschnee", TASK, "powder_snow_bucket", one(death("freeze"))),
    ("advancements/nature", "lightning", "Wetterfühlig", "Lass dich vom Blitz erschlagen", CHALLENGE, "lightning_rod",
     one(death("lightning_bolt"))),
    ("advancements/nature", "void", "Nach unten ist auch ein Weg", "Fall im End ins Leere", TASK, "ender_eye",
     one(death("out_of_world", player={"location": {"dimension": "minecraft:the_end"}}))),

    ("advancements/mobs", "baby", "Zu klein für diese Welt", "Lass dich von einem Baby-Zombie erledigen", TASK, "zombie_head",
     one(killer(entity_type="minecraft:zombie", flags={"is_baby": True}))),
    ("advancements/mobs", "chicken", "Vom Huhn überfahren", "Lass dich von einem Hühnerreiter erledigen", TASK, "chicken",
     one(killer(vehicle={"minecraft:entity_type": "minecraft:chicken"}))),
    ("advancements/mobs", "creeper", "Er wollte nur kuscheln", "Lass dich fünfmal von einem Creeper sprengen", TASK, "gunpowder",
     one(statistic("killed_by", "creeper", 5))),
    ("advancements/mobs", "bee", "Imkerlehrling", "Stirb an einem Bienenstich", TASK, "honeycomb",
     one(killer(entity_type="minecraft:bee"))),
    ("advancements/mobs", "llama", "Ausgespuckt", "Lass dich von einem Lama zu Tode spucken", CHALLENGE, "white_carpet",
     one(killer(entity_type=["minecraft:llama", "minecraft:trader_llama"]))),
    ("advancements/mobs", "wolf", "Bester Freund a. D.", "Lass dich von einem Wolf erledigen", TASK, "bone",
     one(killer(entity_type="minecraft:wolf"))),
    ("advancements/mobs", "golem", "Der Klügere gibt nach", "Lass dich von einem Eisengolem verprügeln", TASK, "iron_block",
     one(killer(entity_type="minecraft:iron_golem"))),
    ("advancements/mobs", "enderman", "Blickkontakt", "Lass dich von einem Enderman erledigen, mit einem Kürbis im Gepäck", GOAL,
     "carved_pumpkin", one(crit("entity_killed_player", entity=entity(entity_type="minecraft:enderman"),
                                player={"type": "minecraft:entity_scores", "entity": "this",
                                        "scores": {"server.pumpkin": {"min": 1}}}))),
]

# Without display and granted again and again: they only run a function of HOOKS
TRIGGERS = {
    "handicap": {"enderman_killed": crit("player_killed_entity", entity=entity(entity_type="minecraft:enderman"))},
    "advancements": {
        "died": crit("entity_hurt_player", player=entity(nbt="{Health:0.0f}")),
        "died_lava": death("lava"),
        "died_fall": crit("entity_hurt_player", player=entity(nbt="{Health:0.0f}"),
                          damage={"type": {"tags": [{"id": "#minecraft:is_fall", "expected": True}]}}),
    },
}


def give(who, name, condition=""):
    return f"{condition and f'execute {condition} run '}advancement grant {who} only server:{name}"


def counted(objective, n, name):
    return [f"scoreboard players add @s {objective} 1", give("@s", name, f"if score @s {objective} matches {n}..")]


def died(kind, name):
    return [f"advancement revoke @s only server:advancements/died_{kind}", *counted(f"server.{kind}", 10, f"advancements/{name}")]


# Functions server:<pack>/<name>; the pack's own functions call them. `load` runs with the pack
HOOKS = {
    "harvest": {
        "load": ["scoreboard objectives add server.crops dummy", "scoreboard objectives add server.wart dummy"],
        "picked": ["# As the player, at the ripe crop, before it is harvested", *counted("server.crops", 500, "harvest/500"),
                   "execute if block ~ ~ ~ minecraft:nether_wart run scoreboard players add @s server.wart 1",
                   give("@s", "harvest/wart", "if score @s server.wart matches 100.."),
                   give("@s", "harvest/netherite", "if items entity @s weapon.mainhand minecraft:netherite_hoe")],
    },
    "graves": {
        "load": ["scoreboard objectives add server.graves dummy"],
        "made": counted("server.graves", 3, "graves/three"),
        "opened": [give("@s", "graves/own"),
                   "# A grave from before this counter existed: never below 0",
                   "execute if score @s server.graves matches 1.. run scoreboard players remove @s server.graves 1"],
    },
    "sit": {
        "load": ["scoreboard objectives add server.sits dummy", "scoreboard objectives add server.y dummy"],
        "sat": ["# As the player who just sat down, at the seat", *counted("server.sits", 50, "sit/50"),
                give("@s", "sit/nether", "if dimension minecraft:the_nether"),
                give("@s", "sit/creeper", "if entity @e[type=minecraft:creeper, distance=..5]"),
                "execute store result score @s server.y run data get entity @s Pos[1]",
                "# Sitting puts the player half a block below the seat",
                give("@s", "sit/high", "if score @s server.y matches 299..")],
    },
    "frames": {"load": ["scoreboard objectives add server.frames dummy"], "hidden": counted("server.frames", 25, "frames/25")},
    "deaths": {
        "load": ["scoreboard objectives add server.causes dummy"],
        "died": ["# As the player who died; every cause counts once",
                 "$execute if entity @s[tag=server.cause.$(cause)] run return 0",
                 "$tag @s add server.cause.$(cause)", *counted("server.causes", 10, "deaths/ten_ways")],
    },
    "nightly": {},
    "events": {
        "load": ["# server.moon 1 = there since the blood moon began; .left / .died since then",
                 *(f"scoreboard objectives add server.{o} {c}" for o, c in [
                     ("moon", "dummy"), ("moonkill", "dummy"), ("fogkill", "dummy"), ("moondied", "deathCount"),
                     ("moonleft", "minecraft.custom:minecraft.leave_game")])],
        "begin": ["$advancement grant @a only server:events/all $(id)",
                  *(f"scoreboard players reset * server.{o}" for o in ["moon", "moonkill", "fogkill", "moondied", "moonleft"])],
        "moon": ["scoreboard players set @a server.moon 1"],
        "survived": ["# The blood moon ended at dawn", give(
            "@s", "events/blood_moon", "as @a[scores={server.moon=1}] unless score @s server.moondied matches 1.. "
                                       "unless score @s server.moonleft matches 1..")],
        "kill": ["# As a player who killed something",
                 "execute if score #kind events.state matches 1 run scoreboard players add @s server.moonkill 1",
                 "execute if score #kind events.state matches 2 run scoreboard players add @s server.fogkill 1",
                 give("@s", "events/blood_50", "if score @s server.moonkill matches 50.."),
                 give("@s", "events/fog", "if score @s server.fogkill matches 10..")],
        "star": ["# Every tick of the night: whoever is this close to fresh star loot picks it up",
                 "execute as @e[type=minecraft:item, tag=server.star] at @s run advancement grant "
                 "@a[distance=..2, gamemode=!spectator] only server:events/star"],
    },
    "hunt": {
        "load": ["scoreboard objectives add server.defend dummy"],
        "second": ["# By score, so a winner who was offline gets it later",
                   *(give("@a[scores={%s}, advancements={server:hunt/%s=false}]" % (s, i), f"hunt/{i}") for s, i in [
                       ("hunt.total=1..", "point"), ("hunt.wins=1..", "king"), ("server.defend=1..", "defend"),
                       ("hunt.wins=10..", "ten")])],
        "won": ["# The winner still has the crown of the last round",
                "$execute if score $(leader) hunt.crown matches 1.. run scoreboard players set $(leader) server.defend 1"],
    },
    "elite": {
        "load": ["# server.dream = number of a player who has a nightmare", "scoreboard objectives add server.elites dummy",
                 "scoreboard objectives add server.dream dummy"],
        "killed": [*counted("server.elites", 1, "elite/kill"), give("@s", "elite/25", "if score @s server.elites matches 25..")],
        "dream": ["# As the player whose nightmare it is",
                  f"execute unless score @s server.dream matches 1.. if score #next server.dream matches {NIGHTMARES}.. "
                  "run scoreboard players set #next server.dream 0",
                  "execute unless score @s server.dream matches 1.. store result score @s server.dream "
                  "run scoreboard players add #next server.dream 1",
                  "execute store result storage server:elite n int 1 run scoreboard players get @s server.dream"],
        "mark": ["# As the elite", "$tag @s add server.dream.$(n)"],
    },
    "cursed": {
        "load": ["# server.wave = number of the last curse, on the player, the markers and the mobs",
                 "scoreboard objectives add server.chests dummy", "scoreboard objectives add server.wave dummy",
                 "scoreboard objectives add server.wavedied deathCount",
                 "schedule function server:cursed/second 1s replace"],
        "opened": ["# As the player, right after the marker cursed.start was made", *counted("server.chests", 5, "cursed/five"),
                   "scoreboard players add #next server.wave 1",
                   "scoreboard players operation @s server.wave = #next server.wave",
                   "scoreboard players operation @n[type=minecraft:marker, tag=cursed.start] server.wave = #next server.wave",
                   "scoreboard players set @s server.wavedied 0"],
        "wave": ["# As the marker cursed.start, before the mobs come",
                 "scoreboard players operation #now server.wave = @s server.wave",
                 'summon minecraft:marker ~ ~ ~ {Tags: ["server.wave", "server.new"]}',
                 "scoreboard players operation @n[type=minecraft:marker, tag=server.new] server.wave = #now server.wave",
                 "tag @e[type=minecraft:marker, tag=server.new] remove server.new"],
        "mob": ["# As a mob of the wave", "tag @s add server.wavemob",
                "scoreboard players operation @s server.wave = #now server.wave"],
        "second": ["schedule function server:cursed/second 1s replace",
                   "execute as @e[type=minecraft:marker, tag=server.wave] at @s run function server:cursed/check"],
        "check": ["# As the place of a wave: over when its mobs are dead. Who died, left or ran away does not get it",
                  "scoreboard players operation #now server.wave = @s server.wave",
                  "execute as @a[distance=..48] if score @s server.wave = #now server.wave "
                  "unless score @s server.wavedied matches 1.. run tag @s add server.me",
                  "execute unless entity @a[tag=server.me] run return run kill @s",
                  "scoreboard players set #left server.wave 0",
                  "execute as @e[tag=server.wavemob] if score @s server.wave = #now server.wave "
                  "run scoreboard players add #left server.wave 1",
                  give("@a[tag=server.me]", "cursed/wave", "if score #left server.wave matches 0"),
                  "tag @a remove server.me",
                  "execute if score #left server.wave matches 0 run kill @s"],
    },
    "run": {},
    "handicap": {
        "enderman_killed": ["advancement revoke @s only server:handicap/enderman_killed", "function handicap:count",
                            give("@s", "handicap/enderman", "if score #n hc.tmp matches 3..")],
        "lucky": ["function handicap:count", give("@s", "handicap/lucky", "if score #n hc.tmp matches 1..")],
    },
    "onebag": {}, "relay": {
        "took": ["# As the next runner",
                 "execute store result score #hp relay.tmp run data get storage relay:bag body.Health 10",
                 give("@s", "relay/low", "if score #hp relay.tmp matches 1..60")],
    },
    "wheel": {
        "load": ["scoreboard objectives add server.wheel dummy"],
        "event": ["$execute as @a unless entity @s[tag=server.wheel.$(id)] run function server:wheel/new {id: \"$(id)\"}",
                  give("@a", "wheel/jackpot", 'if data storage wheel:tmp now{id: "jackpot"}'),
                  give("@a", "wheel/blank", 'if data storage wheel:tmp now{id: "blank"}')],
        "new": ["$tag @s add server.wheel.$(id)", *counted("server.wheel", 25, "wheel/25")],
    },
    "lives": {"win": ["# From #run:win", give("@a", "lives/last", "if score #lives lives.tmp matches 1")]},
    "border": {
        "win": ["# From #run:win", give("@a", "border/small", "if score #st border.tmp matches 2 if score #size border.tmp matches ..320")],
        "started": ["execute store result score #players border.tmp if entity @a[gamemode=!spectator]",
                    give("@a", "border/together", "if score #players border.tmp matches 2..")],
    },
    "trader": {}, "structures": {}, "dungeons": {},
    "advancements": {
        "load": [*(f"scoreboard objectives add server.{o} dummy" for o in ["lava", "fall", "death", "bucket", "fish", "pumpkin"]),
                 "scoreboard players set #1200 server.death 1200",
                 "schedule function server:advancements/second 1s replace"],
        "second": ["# What the living carry: at the moment of death the inventory is already gone (@e leaves out the dead)",
                   "schedule function server:advancements/second 1s replace",
                   *(f"execute as @e[type=minecraft:player] store result score @s server.{o} run clear @s {item} 0"
                     for o, item in [("bucket", "minecraft:water_bucket"), ("fish", "#minecraft:fishes"),
                                     ("pumpkin", "minecraft:carved_pumpkin")])],
        "died": ["# server.death = game time until which another death counts as the second one",
                 "advancement revoke @s only server:advancements/died",
                 "execute store result score #now server.death run time query gametime",
                 give("@s", "advancements/twice", "if score #now server.death <= @s server.death"),
                 "scoreboard players operation @s server.death = #now server.death",
                 "scoreboard players operation @s server.death += #1200 server.death"],
        "died_lava": died("lava", "lava_10"),
        "died_fall": died("fall", "fall_10"),
    },
}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + "\n", encoding="utf-8", newline="\n")


def dump(path, data):
    write(path, json.dumps(data, indent=2, ensure_ascii=False))


def function(path, lines):
    write(path, "\n".join(["# Generated by datapacks/tools/gen_advancements.py", *lines]))


def main():
    packs = {}
    for group, *row in ADVANCEMENTS:
        packs.setdefault(group.split("/")[0], []).append((group, *row))
    assert set(packs) == set(HOOKS)
    for pack, rows in packs.items():
        base = ROOT / pack / "data/server"
        shutil.rmtree(base, ignore_errors=True)
        adv, fun = base / "advancement", base / "function" / pack
        # The same file in every pack
        dump(adv / "root.json", {
            "display": {"icon": {"id": "minecraft:grass_block"}, "title": "Unser Server",
                        "description": "Advancements, die es nur hier gibt",
                        "background": "minecraft:gui/advancements/backgrounds/stone",
                        "show_toast": False, "announce_to_chat": False},
            "criteria": {"tick": {"trigger": "minecraft:tick"}}})
        first, restore = {}, []
        for group, name, title, text, frame, icon, criteria in rows:
            requirements = None
            if isinstance(criteria, tuple):  # ("any", criteria)
                criteria = criteria[1]
                requirements = [list(criteria)]
            tag = f"server.got.{pack}.{name}"
            dump(adv / pack / f"{name}.json", {
                "parent": f"server:{pack}/{first[group]}" if group in first else "server:root",
                "display": {"icon": {"id": f"minecraft:{icon}"}, "title": title, "description": text, "frame": frame},
                "criteria": criteria, **({"requirements": requirements} if requirements else {}),
                "rewards": {"function": f"server:{pack}/got/{name}"}})
            function(fun / "got" / f"{name}.mcfunction", [f"tag @s add {tag}"])
            first.setdefault(group, name)
            restore.append(give("@s", f"{pack}/{name}", f"if entity @s[tag={tag}]"))
        # Minecraft forgets advancements whose pack is off. This one is forgotten with them, so it fires when the pack
        # is back and gives the player everything the tags remember, without the chat messages
        dump(adv / pack / "restore.json", {"criteria": {"tick": {"trigger": "minecraft:tick"}},
                                           "rewards": {"function": f"server:{pack}/restore"}})
        function(fun / "restore.mcfunction", [
            "# As a player who is new or was here while this pack was off",
            f"execute store result storage server:{pack} show int 1 run gamerule show_advancement_messages",
            "gamerule show_advancement_messages false", *restore,
            f"execute if data storage server:{pack} {{show: 1}} run gamerule show_advancement_messages true"])
        for name, criterion in TRIGGERS.get(pack, {}).items():
            dump(adv / pack / f"{name}.json", {"criteria": {"done": criterion}, "rewards": {"function": f"server:{pack}/{name}"}})
        for name, lines in HOOKS[pack].items():
            function(fun / f"{name}.mcfunction", lines)
        if pack == "advancements":
            for name, values in DAMAGE_TAGS.items():
                dump(base / f"tags/damage_type/{name}.json", {"values": values})
        if "load" in HOOKS[pack]:
            tag = ROOT / pack / "data/minecraft/tags/function/load.json"
            values = json.loads(tag.read_text(encoding="utf-8"))["values"] if tag.exists() else []
            if f"server:{pack}/load" not in values:
                dump(tag, {"values": [*values, f"server:{pack}/load"]})
    print(len(ADVANCEMENTS), "advancements in", len(packs), "packs")


if __name__ == "__main__":
    main()
