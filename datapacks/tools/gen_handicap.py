"""Writes the generated files of the handicap data pack (list of handicaps, rolls, checks).

Run from the repo root: python -I datapacks/tools/gen_handicap.py datapacks/handicap
Add a handicap: one row in HANDICAPS, `once per second` commands included. load/tick/menu are hand-written.
"""
import json
import shutil
import sys
from pathlib import Path


def attr(name, value, op="add_multiplied_total"):
    return ("attr", name, value, op)


def effect(name, level=0, seconds=3):
    return f"effect give @s minecraft:{name} {seconds} {level} true"


def chance(seconds, *commands):
    """Random event: at once, then every `seconds` on average (half to one and a half times that)."""
    return ("chance", seconds, commands)


SOUND = "playsound {} master @s ~ ~ ~ 1 1"

# id, English name, English text, German name, German text, what happens once per second.
# Commands run as and at the player.
HANDICAPS = [
    ("blind", "Pea soup", "You can only see a few blocks.", "Waschküche", "Du siehst nur ein paar Blöcke weit.",
     [effect("blindness", 0, 5)]),
    ("tiny", "Shrunk", "Half as tall, short reach.", "Geschrumpft", "Nur halb so groß, kurze Reichweite.",
     [attr("scale", -0.5), attr("block_interaction_range", -1.5, "add_value")]),
    ("giant", "Giant", "Doors are for other people.", "Riese", "Türen sind was für andere.",
     [attr("scale", 0.6)]),
    ("lead", "Lead feet", "You cannot jump.", "Bleifüße", "Du kannst nicht springen.",
     [attr("jump_strength", -1)]),
    ("snail", "Snail", "You are a lot slower.", "Schnecke", "Du bist deutlich langsamer.",
     [attr("movement_speed", -0.35)]),
    ("glass", "Glass bones", "Double fall damage.", "Glasknochen", "Doppelter Fallschaden.",
     [attr("fall_damage_multiplier", 1)]),
    ("noodle", "Noodle arms", "You only deal half the melee damage.", "Nudelarme", "Du machst nur halben Nahkampfschaden.",
     [attr("attack_damage", -0.5)]),
    ("blunt", "Butter pickaxe", "Mining takes much longer.", "Butterspitzhacke", "Abbauen dauert viel länger.",
     [attr("block_break_speed", -0.6)]),
    ("hearts", "Faint heart", "4 hearts less.", "Schwaches Herz", "4 Herzen weniger.",
     [attr("max_health", -8, "add_value")]),
    ("arms", "T. rex arms", "You can only reach 2 blocks.", "T-Rex-Arme", "Du reichst nur 2 Blöcke weit.",
     [attr("block_interaction_range", -2.5, "add_value"), attr("entity_interaction_range", -1, "add_value")]),
    ("sluggish", "Sluggish swings", "Your attacks recharge at half speed.", "Lahme Hiebe", "Deine Angriffe laden halb so schnell auf.",
     [attr("attack_speed", -0.5)]),
    ("hungry", "Bottomless pit", "You are always hungry.", "Fass ohne Boden", "Du hast ständig Hunger.",
     [effect("hunger", 1)]),
    ("water", "Made of sugar", "Water hurts you.", "Aus Zucker", "Wasser tut dir weh.",
     ["execute if block ~ ~ ~ minecraft:water run damage @s 1 minecraft:drown"]),
    ("vampire", "Vampire", "Sunlight burns you unless you wear a helmet.", "Vampir", "Sonnenlicht verbrennt dich, außer mit Helm.",
     ["execute if predicate handicap:sunlight unless items entity @s armor.head * run damage @s 1 minecraft:on_fire"]),
    ("dark", "Night blind", "In the dark you see nothing at all.", "Nachtblind", "Im Dunkeln siehst du gar nichts.",
     ["execute if predicate handicap:dark run " + effect("blindness", 0, 4)]),
    ("armor", "Metal allergy", "You cannot wear armor.", "Rüstungsallergie", "Du kannst keine Rüstung tragen.",
     [f'execute if items entity @s armor.{s} * run function handicap:drop {{slot: "armor.{s}", delay: 10}}'
      for s in ("head", "chest", "legs", "feet")]),
    ("pollen", "Hay fever", "Flowers near you make you sick.", "Heuschnupfen", "Blumen in deiner Nähe machen dich krank.",
     ["function handicap:pollen"]),
    ("tight", "Claustrophobia", "Low ceilings slow you down.", "Platzangst", "Niedrige Decken machen dich langsam.",
     ["execute unless block ~ ~2 ~ #minecraft:air run " + effect("slowness", 1, 2)]),
    ("fear", "Scaredy-cat", "Monsters nearby make you weak and slow.", "Angsthase", "Monster in der Nähe machen dich schwach und langsam.",
     [f"execute if entity @e[type=#handicap:scary, distance=..8] run {effect(e)}" for e in ("weakness", "slowness")]),
    ("breath", "Short of breath", "More than 5 seconds of sprinting wears you out.", "Keine Puste", "Mehr als 5 Sekunden Sprinten macht dich fertig.",
     ["execute if predicate handicap:sprinting run scoreboard players add @s hc.sprint 1",
      "execute unless predicate handicap:sprinting run scoreboard players set @s hc.sprint 0",
      "execute if score @s hc.sprint matches 6.. run " + effect("slowness", 2, 5)]),
    ("insomnia", "Insomnia", "You cannot sleep.", "Schlaflos", "Du kannst nicht schlafen.",
     ["execute if data entity @s sleeping_pos run damage @s 1 minecraft:generic"]),
    ("seasick", "Seasick", "The world wobbles now and then.", "Seekrank", "Ab und zu wackelt die Welt.",
     [chance(25, effect("nausea", 0, 10))]),
    ("nap", "Power nap", "You nod off at random.", "Sekundenschlaf", "Du nickst zufällig kurz ein.",
     [chance(60, effect("blindness", 0, 4), effect("slowness", 6, 4))]),
    ("hiccup", "Hiccups", "Your view jumps at random.", "Schluckauf", "Dein Blick zuckt zufällig.",
     [chance(8, "rotate @s ~12 ~-18", SOUND.format("minecraft:entity.frog.ambient"))]),
    ("butter", "Butterfingers", "You sometimes drop what you hold.", "Butterfinger", "Manchmal fällt dir was aus der Hand.",
     [chance(45, 'execute if items entity @s weapon.mainhand * run function handicap:drop {slot: "weapon.mainhand", delay: 40}')]),
    ("scatter", "Scatterbrain", "Your items swap places.", "Schussel", "Deine Items tauschen die Plätze.",
     [chance(20, "function handicap:shuffle")]),
    ("paper", "Paper armor", "Your armor protects only half as much.", "Papprüstung", "Deine Rüstung schützt nur halb so gut.",
     [attr("armor", -0.5), attr("armor_toughness", -0.5)]),
    ("balloon", "Balloon", "You drift through the air far too long.", "Luftballon", "Du schwebst viel zu lange durch die Luft.",
     [attr("gravity", -0.75)]),
    ("flea", "Flea", "You jump far too high.", "Floh", "Du springst viel zu hoch.",
     [attr("jump_strength", 0.8)]),
    ("turbo", "Turbo", "You are much too fast.", "Turbo", "Du bist viel zu schnell.",
     [attr("movement_speed", 1.5)]),
    ("stiff", "Stiff knees", "You have to jump even onto slabs and stairs.", "Steife Knie", "Sogar auf Stufen und Treppen musst du springen.",
     [attr("step_height", -1)]),
    ("tinder", "Tinder", "You burn three times as long.", "Zunder", "Du brennst dreimal so lange.",
     [attr("burning_time", 2)]),
    ("creaky", "Creaky joints", "Sneaking barely gets you anywhere.", "Knarzende Gelenke", "Schleichend kommst du kaum voran.",
     [attr("sneaking_speed", -0.7)]),
    ("soles", "Thin soles", "Even a fall of 2 blocks hurts.", "Dünne Sohlen", "Schon ein Sturz aus 2 Blöcken tut weh.",
     [attr("safe_fall_distance", -2, "add_value")]),
    ("lungs", "Tiny lungs", "You cannot hold your breath under water.", "Mini-Lunge", "Du kannst unter Wasser nicht die Luft anhalten.",
     ["execute anchored eyes positioned ^ ^ ^ if block ~ ~ ~ minecraft:water run damage @s 2 minecraft:drown"]),
    ("barefoot", "Tender feet", "Without boots, stone slows you down.", "Zarte Füße", "Ohne Schuhe macht dich Stein langsam.",
     ["execute if block ~ ~-0.5 ~ #minecraft:base_stone_overworld unless items entity @s armor.feet * run " + effect("slowness", 1, 2)]),
    ("rain", "Bad weather blues", "Rain makes you weak and slow.", "Wetterfühlig", "Regen macht dich schwach und langsam.",
     [f"execute if predicate handicap:rain run {effect(e)}" for e in ("weakness", "slowness")]),
    ("heat", "Heat stroke", "The Nether makes you weak and hungry.", "Hitzschlag", "Der Nether macht dich schwach und hungrig.",
     [f"execute if dimension minecraft:the_nether run {effect(e)}" for e in ("weakness", "hunger")]),
    ("heights", "Fear of heights", "Above height 90 your knees go weak.", "Höhenangst", "Über Höhe 90 bekommst du weiche Knie.",
     [f"execute if entity @s[y=90, dy=1000] run {effect(e, 0, n)}" for e, n in (("slowness", 3), ("nausea", 5))]),
    ("depths", "Fear of the deep", "Below height 0 you mine very slowly.", "Tiefenangst", "Unter Höhe 0 baust du sehr langsam ab.",
     ["execute if entity @s[y=-1000, dy=999] run " + effect("mining_fatigue")]),
    ("clingy", "Clingy", "You get weak when your teammates are more than 20 blocks away.", "Klette",
     "Du wirst schwach, wenn die anderen mehr als 20 Blöcke weg sind.",
     [f"execute if entity @a[distance=0.01.., gamemode=!spectator] unless entity @a[distance=0.01..20, gamemode=!spectator] run {effect(e)}"
      for e in ("weakness", "slowness")]),
    ("hoarder", "Heavy pockets", "More than 300 items slow you down.", "Schwere Taschen", "Mehr als 300 Items machen dich langsam.",
     ["execute store result score #c hc.tmp run clear @s * 0",
      "execute if score #c hc.tmp matches 301.. run " + effect("slowness", 1)]),
    ("paranoia", "Paranoia", "You hear creepers that are not there.", "Verfolgungswahn", "Du hörst Creeper, die gar nicht da sind.",
     [chance(30, "playsound minecraft:entity.creeper.primed hostile @s ^ ^ ^-2 1 0.5")]),
    ("helium", "Helium", "Now and then you simply float up.", "Helium", "Ab und zu hebst du einfach ab.",
     [chance(45, effect("levitation", 1, 2))]),
    ("hole", "Hole in the pocket", "You lose items from your inventory now and then.", "Loch in der Tasche", "Ab und zu fällt etwas aus deinem Inventar.",
     [chance(30, "function handicap:hole")]),
    ("spin", "No sense of direction", "Sometimes you suddenly face the other way.", "Orientierungslos", "Manchmal schaust du plötzlich in die andere Richtung.",
     [chance(30, "rotate @s ~180 ~")]),
    ("forget", "Forgetful", "Your experience trickles away.", "Vergesslich", "Deine Erfahrung rinnt dir davon.",
     [chance(10, "experience add @s -5 points")]),
    ("hands", "Two left hands", "Your hands swap what they hold.", "Zwei linke Hände", "Deine Hände tauschen, was sie halten.",
     [chance(15, "function handicap:swap_hands")]),
    ("cramp", "Cramp", "Your arms fail you at random.", "Muskelkrampf", "Deine Arme versagen zufällig.",
     [chance(40, effect("mining_fatigue", 2, 8), effect("weakness", 1, 8))]),
    ("flicker", "Loose contact", "The light goes out now and then.", "Wackelkontakt", "Ab und zu geht das Licht aus.",
     [chance(35, effect("darkness", 0, 8))]),
    ("cold", "Always freezing", "Cold regions make you slow and tired.", "Frostbeule", "Kalte Gegenden machen dich langsam und müde.",
     [f"execute if biome ~ ~ ~ #minecraft:spawns_cold_variant_farm_animals run {effect(e)}" for e in ("slowness", "mining_fatigue")]),
    ("gold", "Gold allergy", "Gold in your inventory makes you weak and slow.", "Goldallergie", "Gold im Inventar macht dich schwach und langsam.",
     [f"execute if items entity @s container.* #minecraft:piglin_loved run {effect(e)}" for e in ("weakness", "slowness")]),
    ("fidget", "Fidgety", "Standing still for more than 5 seconds makes you very hungry.", "Zappelphilipp",
     "Mehr als 5 Sekunden stillstehen macht dich sehr hungrig.", ["function handicap:fidget"]),
    ("knee", "Bad knee", "Every tenth jump hurts.", "Knieprobleme", "Jeder zehnte Sprung tut weh.", ["function handicap:knee"]),
    ("fur", "Pet allergy", "Animals near you make you sneeze.", "Tierhaarallergie", "Tiere in deiner Nähe bringen dich zum Niesen.",
     ["execute if entity @e[type=#handicap:furry, distance=..5] run function handicap:sneeze"]),
    ("target", "Target", "Now and then an arrow comes from above.", "Zielscheibe", "Ab und zu kommt ein Pfeil von oben.",
     [chance(35, "execute if block ~ ~3 ~ #minecraft:air if block ~ ~4 ~ #minecraft:air run summon minecraft:arrow ~ ~4 ~ {Motion: [0d, -1d, 0d], pickup: 0b}")]),
    ("trip", "Clumsy", "You trip over your own feet when sprinting.", "Tollpatsch", "Beim Sprinten stolperst du über deine eigenen Füße.",
     [chance(10, "execute if predicate handicap:sprinting run function handicap:trip")]),
    ("vermin", "Vermin", "Now and then something crawls out of your pocket.", "Ungeziefer", "Ab und zu krabbelt etwas aus deiner Tasche.",
     [chance(70, "summon minecraft:endermite ~ ~ ~", SOUND.format("minecraft:entity.endermite.ambient"))]),
    ("loner", "Loner", "You get weak when teammates are within 8 blocks.", "Einzelgänger", "Du wirst schwach, wenn andere näher als 8 Blöcke sind.",
     [f"execute if entity @a[distance=0.01..8, gamemode=!spectator] run {effect(e)}" for e in ("weakness", "mining_fatigue")]),
    ("cave", "Cabin fever", "After 2 minutes without open sky you feel sick.", "Höhlenkoller", "Nach 2 Minuten ohne freien Himmel wird dir schlecht.",
     ["execute if predicate handicap:sky run scoreboard players set @s hc.cave 0",
      "scoreboard players add @s hc.cave 1",
      "execute if score @s hc.cave matches 121.. run " + effect("nausea", 0, 5),
      "execute if score @s hc.cave matches 121.. run " + effect("slowness")]),
    ("ice", "Ice skates", "Every floor is as slippery as ice.", "Schlittschuhe", "Jeder Boden ist glatt wie Eis.",
     [attr("friction_modifier", -0.8)]),
    ("rubber", "Rubber soles", "You bounce when you land.", "Gummisohlen", "Du hüpfst beim Landen wieder hoch.",
     [attr("bounciness", 0.7, "add_value")]),
    # These act on an advancement (see EVENTS)
    ("jumpy", "Shell shock", "Every hit slows you down.", "Schreckhaft", "Jeder Treffer macht dich langsam.", []),
    ("sweet", "Sugar shock", "Sweet food hurts you.", "Zuckerschock", "Süßes tut dir weh.", []),
    ("bread", "Gluten-free", "Bread and cookies make you sick.", "Glutenfrei", "Von Brot und Keksen wird dir schlecht.", []),
    ("meat", "Vegetarian", "Meat makes you sick.", "Vegetarier", "Von Fleisch wird dir schlecht.", []),
    ("potion", "Teetotaler", "Drinks from bottles make you sick.", "Abstinenzler", "Von Getränken aus Flaschen wird dir schlecht.", []),
    ("fish", "Fish allergy", "Fish makes you sick.", "Fischallergie", "Von Fisch wird dir schlecht.", []),
    ("veggie", "Picky eater", "Vegetables make you sick.", "Gemüsemuffel", "Von Gemüse wird dir schlecht.", []),
    ("rebound", "Boomerang", "Every hit you land hurts you too.", "Bumerang", "Jeder deiner Treffer tut auch dir weh.", []),
    ("guilt", "Guilty conscience", "After every kill you see black.", "Schlechtes Gewissen", "Nach jedem Kill wird dir schwarz vor Augen.", []),
    ("builder", "Back pain", "Placing a block slows you down.", "Rückenschmerzen", "Blöcke setzen macht dich langsam.", []),
]


def eat(items):
    return {"trigger": "minecraft:consume_item", "conditions": {"item": {"items": items}}}


SICK = [effect("nausea", 0, 10), effect("poison", 0, 5), effect("hunger", 2, 15)]
EVENTS = {
    "jumpy": ({"trigger": "minecraft:entity_hurt_player"}, [effect("slowness", 2, 2)]),
    "sweet": (eat([f"minecraft:{i}" for i in (
        "apple", "golden_apple", "enchanted_golden_apple", "cookie", "pumpkin_pie", "honey_bottle",
        "sweet_berries", "glow_berries", "melon_slice", "chorus_fruit")]), ["damage @s 5 minecraft:magic"]),
    "bread": (eat(["minecraft:bread", "minecraft:cookie", "minecraft:pumpkin_pie"]), SICK),
    "meat": (eat("#minecraft:meat"), SICK),
    "potion": (eat(["minecraft:potion", "minecraft:honey_bottle", "minecraft:ominous_bottle"]), SICK),
    "fish": (eat("#minecraft:fishes"), SICK),
    "veggie": (eat([f"minecraft:{i}" for i in (
        "carrot", "golden_carrot", "potato", "baked_potato", "poisonous_potato", "beetroot", "beetroot_soup",
        "mushroom_stew", "suspicious_stew", "rabbit_stew", "dried_kelp")]), SICK),
    "rebound": ({"trigger": "minecraft:player_hurt_entity"}, ["damage @s 1 minecraft:generic"]),
    "guilt": ({"trigger": "minecraft:player_killed_entity"}, [effect("blindness", 0, 4)]),
    "builder": ({"trigger": "minecraft:placed_block"}, [effect("slowness", 1, 2)]),
}


def second(hid, rows):
    """The lines for attributes.mcfunction and the commands of the handicap's own function."""
    lines, own = [], []
    for row in rows:
        if row[0] == "attr":
            # Set again every second: a death drops modifiers, and `clear` only has to reset the score
            _, name, value, op = row
            lines.append(f"execute if score @s hc.{hid} matches 1.. run attribute @s minecraft:{name} modifier add handicap:{hid} {value} {op}")
            lines.append(f"execute unless score @s hc.{hid} matches 1.. run attribute @s minecraft:{name} modifier remove handicap:{hid}")
        elif row[0] == "chance":
            # hc.next.<id> = seconds until the next event; unset at first, so the first one comes at once
            assert len(rows) == 1, "the return would skip the other rows"
            own += [f"scoreboard players remove @s hc.next.{hid} 1",
                    f"execute if score @s hc.next.{hid} matches 1.. run return 0",
                    f"execute store result score @s hc.next.{hid} run random value {row[1] // 2}..{row[1] * 3 // 2}",
                    *row[2]]
        else:
            own.append(row)
    return lines, own


def main(pack):
    data = pack / "data/handicap"
    head = "# Generated by datapacks/tools/gen_handicap.py"

    def write(name, lines):
        path = data / "function" / f"{name}.mcfunction"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join([head, *lines]) + "\n", encoding="utf-8", newline="\n")

    ids = [h[0] for h in HANDICAPS]
    assert len(set(ids)) == len(ids) and set(EVENTS) <= set(ids)
    assert all(rows or hid in EVENTS for hid, *_, rows in HANDICAPS)
    for old in ("function/do", "function/event", "advancement"):
        shutil.rmtree(data / old, ignore_errors=True)

    timers = [f"hc.next.{h[0]}" for h in HANDICAPS if any(row[0] == "chance" for row in h[5])]
    write("objectives", ["# hc.<id>: 1.. = has it (the order in which the player got it), 0 / unset = no, -1 = had it before",
                         *[f"scoreboard objectives add hc.{i} dummy" for i in ids],
                         "# Seconds until the next random event", *[f"scoreboard objectives add {t} dummy" for t in timers]])
    write("remove_objectives", [f"scoreboard objectives remove {o}" for o in [f"hc.{i}" for i in ids] + timers])
    write("clear", ["# As a player: lose all handicaps (attributes follow within a second)",
                    *[f"scoreboard players reset @s {o}" for o in [f"hc.{i}" for i in ids] + timers]])
    write("clear_everybody", ["# Offline players too. Who had it gets -1 (order -> 1 -> -1; -1 -> 1 -> -1; 0 stays 0)",
                              *[f"scoreboard players operation * hc.{i} {op}" for i in ids
                                for op in ("< #1 hc.tmp", "%= #2 hc.tmp", "*= #-1 hc.tmp")]])
    write("pick", ["# As a player: give handicap number #r. Returns 1 if the player did not have it yet",
                   *[f"execute if score #r hc.tmp matches {n} run return run function handicap:give "
                     + "{" + ", ".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in
                                       zip(("id", "en", "ent", "de", "det"), h[:5])) + "}"
                     for n, h in enumerate(HANDICAPS, 1)]])
    write("forget", ["# As a player: had them all, start over",
                     *[f"execute if score @s hc.{i} matches ..-1 run scoreboard players reset @s hc.{i}" for i in ids]])
    write("random", [f"execute store result score #r hc.tmp run random value 1..{len(ids)}"])
    write("count", ["scoreboard players set #n hc.tmp 0", "scoreboard players set #min hc.tmp 2147483647",
                    *[line for i in ids for line in (
                        f"execute if score @s hc.{i} matches 1.. run scoreboard players add #n hc.tmp 1",
                        f"execute if score @s hc.{i} matches 1.. run scoreboard players operation #min hc.tmp < @s hc.{i}")]])
    write("drop_oldest", [f"execute if score @s hc.{i} = #min hc.tmp run return run scoreboard players set @s hc.{i} -1"
                          for i in ids])
    write("list", ["# As the player who ran /trigger handicap",
                   *[f"tellraw @s[scores={{lang.de={lang}, hc.{h[0]}=1..}}] "
                     + json.dumps([{"text": f"  ✖ {h[k]}", "color": "red"}, {"text": f" – {h[k + 1]}", "color": "gray"}],
                                  ensure_ascii=False)
                     for h in HANDICAPS for lang, k in ((0, 1), (1, 3))]])
    attributes = ["# Once per second as every player, also while a run is paused or over: removes what is gone"]
    lines = ["# Once per second as and at every player"]
    for hid, *_, rows in HANDICAPS:
        attribute_lines, own = second(hid, rows)
        attributes += attribute_lines
        if own:
            write(f"do/{hid}", own)
            lines.append(f"execute if score @s hc.{hid} matches 1.. run function handicap:do/{hid}")
    write("attributes", attributes)
    write("own", ["# As a player: the own handicaps -> storage handicap:tmp own", "data modify storage handicap:tmp own set value []",
                  *[f"execute if score @s hc.{h[0]} matches 1.. run data modify storage handicap:tmp own append value "
                    + json.dumps(dict(zip(("en", "ent", "de", "det"), h[1:5])), ensure_ascii=False) for h in HANDICAPS]])
    write("second", lines)
    write("pollen", ["execute " + f"if block ~{x} ~{y} ~{z} #minecraft:flowers run return run {effect('poison', 0, 3)}"
                     for y in (0, 1) for x in range(-2, 3) for z in range(-2, 3)])
    for hid, (criterion, commands) in EVENTS.items():
        path = data / "advancement" / f"{hid}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"criteria": {"event": criterion}, "rewards": {"function": f"handicap:event/{hid}"}},
                                   indent=2) + "\n", encoding="utf-8", newline="\n")
        write(f"event/{hid}", [f"advancement revoke @s only handicap:{hid}",
                               "execute unless function handicap:active run return 0",
                               *[f"execute if score @s hc.{hid} matches 1.. run {c}" for c in commands]])
    print(len(ids), "handicaps")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
