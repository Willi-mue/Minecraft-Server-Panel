scoreboard players add #h wheel.tmp 1
execute if score #h wheel.tmp matches ..13 if block ~ ~1 ~ #minecraft:air positioned ~ ~1 ~ run return run function wheel:anvil_up
# Ceiling too low: no anvil
execute if score #h wheel.tmp matches ..4 run return 0
summon minecraft:falling_block ~ ~ ~ {Tags: ["wheel.temp"], BlockState: "minecraft:anvil", Time: 1, CancelDrop: true, DropItem: false, HurtEntities: true, FallHurtAmount: 1f, FallHurtMax: 5}
playsound minecraft:block.anvil.place master @s ~ ~ ~ 1 1.6
