# Run this before switching the pack off. lang.* stays: other packs use it
schedule clear tape:second
schedule clear tape:tick
kill @e[type=minecraft:interaction, tag=tape.cover]
tag @a remove tape.hold
data remove storage tape:tmp box
scoreboard objectives remove tape.state
scoreboard objectives remove tape.x1
scoreboard objectives remove tape.y1
scoreboard objectives remove tape.z1
scoreboard objectives remove tape.x2
scoreboard objectives remove tape.y2
scoreboard objectives remove tape.z2
scoreboard objectives remove tape.dim
scoreboard objectives remove tape.show
scoreboard objectives remove tape.last
scoreboard objectives remove tape.tmp
tellraw @s {text: "Maßband: aufgeräumt, das Pack kann jetzt aus.", color: "gray"}
