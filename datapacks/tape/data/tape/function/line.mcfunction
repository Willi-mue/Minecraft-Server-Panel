particle minecraft:dust{color: [1.0, 0.8, 0.1], scale: 1.0} ~ ~ ~ 0 0 0 0 1 force @s
scoreboard players remove #i tape.tmp 1
$execute if score #i tape.tmp matches 0.. positioned ~$(x) ~$(y) ~$(z) run function tape:line {x: $(x), y: $(y), z: $(z)}
