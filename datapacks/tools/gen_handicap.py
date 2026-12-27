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


def chance(one_in, *commands):
    """Random event: on average every `one_in` seconds."""
    return ("chance", one_in, commands)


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
    # These act on an advancement (see EVENTS)
    ("jumpy", "Shell shock", "Every hit slows you down.", "Schreckhaft", "Jeder Treffer macht dich langsam.", []),
    ("sweet", "Sugar shock", "Sweet food hurts you.", "Zuckerschock", "Süßes tut dir weh.", []),
    ("bread", "Gluten-free", "Bread and cookies make you sick.", "Glutenfrei", "Von Brot und Keksen wird dir schlecht.", []),
    ("meat", "Vegetarian", "Meat makes you sick.", "Vegetarier", "Von Fleisch wird dir schlecht.", []),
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
            own.append(f"execute store result score #c hc.tmp run random value 1..{row[1]}")
            own += [f"execute if score #c hc.tmp matches 1 run {c}" for c in row[2]]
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

    write("objectives", ["# hc.<id>: 0 / unset = no, else the order in which the player got it",
                         *[f"scoreboard objectives add hc.{i} dummy" for i in ids]])
    write("remove_objectives", [f"scoreboard objectives remove hc.{i}" for i in ids])
    write("clear", ["# As a player: lose all handicaps (attributes follow within a second)",
                    *[f"scoreboard players reset @s hc.{i}" for i in ids]])
    write("clear_everybody", ["# Offline players too", *[f"scoreboard players reset * hc.{i}" for i in ids]])
    write("pick", ["# As a player: give handicap number #r. Returns 1 if the player did not have it yet",
                   *[f"execute if score #r hc.tmp matches {n} run return run function handicap:give "
                     + "{" + ", ".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in
                                       zip(("id", "en", "ent", "de", "det"), h[:5])) + "}"
                     for n, h in enumerate(HANDICAPS, 1)]])
    write("random", [f"execute store result score #r hc.tmp run random value 1..{len(ids)}"])
    write("count", ["scoreboard players set #n hc.tmp 0", "scoreboard players set #min hc.tmp 2147483647",
                    *[line for i in ids for line in (
                        f"execute if score @s hc.{i} matches 1.. run scoreboard players add #n hc.tmp 1",
                        f"execute if score @s hc.{i} matches 1.. run scoreboard players operation #min hc.tmp < @s hc.{i}")]])
    write("drop_oldest", [f"execute if score @s hc.{i} = #min hc.tmp run return run scoreboard players reset @s hc.{i}"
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
