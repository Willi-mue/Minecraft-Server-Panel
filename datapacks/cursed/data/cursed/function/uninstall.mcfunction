# Before switching the pack off. The mobs stay (they despawn like others); lang objectives stay: other packs use them too
schedule clear cursed:due
schedule clear server:cursed/second
kill @e[type=minecraft:marker,tag=server.wave]
kill @e[type=minecraft:marker,tag=cursed.start]
kill @e[type=minecraft:marker,tag=cursed.chest]
kill @e[type=minecraft:marker,tag=cursed.walk]
scoreboard objectives remove cursed.state
data remove storage cursed:cart slot
tellraw @s[scores={lang.de=0}] {text: "Cursed chests: state removed. You can switch the pack off now.", color: "gray"}
tellraw @s[scores={lang.de=1}] {text: "Verfluchte Truhen: Zustand entfernt. Du kannst das Pack jetzt ausschalten.", color: "gray"}
