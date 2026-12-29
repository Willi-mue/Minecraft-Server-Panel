execute as @a unless score @s lang.left matches 0 run function relay:hello
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function relay:lang {de: 1}
execute as @a[scores={english=1..}] run function relay:lang {de: 0}
kill @e[type=minecraft:item_display, tag=relay.hold]
execute as @a[tag=relay.run] unless score @s relay.turn = #turn relay.tmp run function relay:stale
execute if score #on relay.tmp matches 0 as @a[tag=relay.in] at @s run function relay:release
execute if score #on relay.tmp matches 1 run function relay:playing
execute if data storage relay:bag due[0] run function relay:due
