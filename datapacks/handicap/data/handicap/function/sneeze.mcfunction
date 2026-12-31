# As and at a player, once per second while an animal is near
effect give @s minecraft:weakness 3 0 true
execute store result score #c hc.tmp run random value 1..5
execute unless score #c hc.tmp matches 1 run return 0
playsound minecraft:entity.panda.sneeze master @a ~ ~ ~ 1 1
particle minecraft:sneeze ^ ^1.5 ^0.4 0.1 0.1 0.1 0.02 10
rotate @s ~ ~25
effect give @s minecraft:slowness 1 3 true
