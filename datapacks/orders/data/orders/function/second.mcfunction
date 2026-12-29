schedule function orders:second 1s
# Nothing happens while nobody is online: a week only passes when somebody plays
execute unless entity @a run return 0
execute as @a unless score @s lang.left matches 0 run function orders:hello
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function orders:lang {de: 1}
execute as @a[scores={english=1..}] run function orders:lang {de: 0}
execute as @a[scores={auftrag=1..}] run function orders:show
execute as @a[scores={order=1..}] run function orders:show
scoreboard players enable @a auftrag
scoreboard players enable @a order
execute if entity @a[advancements={minecraft:story/enter_the_nether=true}] run scoreboard players set #nether orders.state 1
execute if entity @a[advancements={minecraft:story/enter_the_end=true}] run scoreboard players set #end orders.state 1
execute store result score #now orders.state if predicate orders:night
# A day is over at dawn, also when the night was slept away. During a run (also paused) everything waits: its
# packs swap whole inventories, and nobody has time for orders
scoreboard players set #run orders.state 0
execute if score #phase run.state matches 1..2 run scoreboard players set #run orders.state 1
execute if score #run orders.state matches 0 if score #now orders.state matches 0 if score #night orders.state matches 1 run function orders:dawn
scoreboard players operation #night orders.state = #now orders.state
execute if score #run orders.state matches 1 run return 0
execute unless score #on orders.state matches 1..2 run function orders:start
execute as @a unless score @s orders.seen = #week orders.state run function orders:announce
scoreboard players add @a orders.play 1
execute as @a[scores={orders.play=600..}] unless score @s orders.in matches 1 at @s run function orders:active
# Only loaded barrels
execute as @e[type=minecraft:marker, tag=orders.barrel] at @s if loaded ~ ~ ~ run function orders:barrel
# @e leaves out dead players
execute as @e[type=minecraft:player, gamemode=!spectator, scores={orders.due=1..}] run function orders:reward
