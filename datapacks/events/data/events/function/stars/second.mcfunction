# Once a second: a star in the sky for about every second player, and now and then one that lands
execute as @a at @s if dimension minecraft:overworld if predicate events:half run function events:stars/sky
scoreboard players remove #fall events.state 1
execute if score #fall events.state matches ..0 run function events:stars/fall
