# Once a second instead of every tick: language, and who holds a tape. Only then tape:tick runs
schedule function tape:second 1s
execute as @a unless score @s lang.left matches 0 run function tape:hello
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function tape:lang {de: 1}
execute as @a[scores={english=1..}] run function tape:lang {de: 0}
execute as @a[gamemode=!spectator] if items entity @s weapon.mainhand minecraft:trial_key[minecraft:custom_data~{tape: 1b}] run tag @s add tape.hold
execute if entity @a[tag=tape.hold] run return run schedule function tape:tick 1t
kill @e[type=minecraft:interaction, tag=tape.cover]
