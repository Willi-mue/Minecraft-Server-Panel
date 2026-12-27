"""Writes the generated files of the wheel data pack (list of events and what they do).

Run from the repo root: python -I datapacks/tools/gen_wheel.py datapacks/wheel
Add an event: one row in EVENTS. The spin, clock and helpers (scatter, hop, swap, ...) are hand-written.
"""
import json
import shutil
import sys
from pathlib import Path

GOOD, BAD, ODD = "green", "red", "light_purple"


def effect(name, level=0, seconds=60, hide="true"):
    return f"effect give @s minecraft:{name} {seconds} {level} {hide}"


def mobs(count, nbt, then=()):
    """Entities around the player; they carry wheel.temp and vanish when the event ends."""
    kind, _, data = nbt.partition(" ")
    data = data.strip("{}")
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
    ("flicker", BAD, "Hiccup in space", "You blink around every ten seconds.", "Raumstolpern", "Alle zehn Sekunden landet ihr woanders.", 31,
     {"start": ["function wheel:hop"], "second": ["execute if score #ten wheel.tmp matches 0 run function wheel:hop"]}),
    ("dizzy", BAD, "Merry-go-round", "Where was I going?", "Karussell", "Wo wollte ich noch mal hin?", 25,
     {"start": [effect("nausea", 0, 25)],
      "second": ["execute store result score #c wheel.tmp run random value 1..3",
                 "execute if score #c wheel.tmp matches 1 run rotate @s ~150 ~"]}),
    ("hunger", BAD, "Rumbling stomach", "Better have a snack with you.", "Magenknurren", "Hoffentlich habt ihr was zu essen dabei.", 30,
     {"start": [effect("hunger", 24, 30)]}),
    ("liftoff", BAD, "Lift-off", "The way down is gentle.", "Abheben", "Runter geht es sanft.", 0,
     {"start": [effect("levitation", 4, 4), effect("slow_falling", 0, 25)]}),
]


def main(pack):
    functions = pack / "data/wheel/function"
    for part in ("start", "second", "finish", "event"):
        shutil.rmtree(functions / part, ignore_errors=True)

    def write(name, lines):
        path = functions / f"{name}.mcfunction"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(["# Generated by datapacks/tools/gen_wheel.py", *lines]) + "\n",
                        encoding="utf-8", newline="\n")

    ids = [e[0] for e in EVENTS]
    assert len(set(ids)) == len(ids) and all(e[6] <= 60 for e in EVENTS)
    keys = ("id", "color", "en", "ent", "de", "det", "seconds")
    write("random", ["# #r = a random event, not the last one, and no swapping when alone",
                     f"execute store result score #r wheel.tmp run random value 1..{len(ids)}",
                     "execute if score #r wheel.tmp = #last wheel.tmp run return run function wheel:random",
                     "execute store result score #n wheel.tmp if entity @e[type=minecraft:player, gamemode=!spectator]",
                     f"execute if score #r wheel.tmp matches {ids.index('swap') + 1} if score #n wheel.tmp matches ..1 run function wheel:random"])
    write("lookup", ["# Event number #r -> storage wheel:tmp e",
                     *[f"execute if score #r wheel.tmp matches {n} run data modify storage wheel:tmp e set value "
                       + json.dumps(dict(zip(keys, e)), ensure_ascii=False) for n, e in enumerate(EVENTS, 1)]])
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
    print(len(ids), "events")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
