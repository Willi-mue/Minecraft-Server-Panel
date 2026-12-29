# Nothing happens while nobody is online: a round only ends when somebody sees it
execute unless entity @a run return 0
execute as @a unless score @s lang.left matches 0 run function hunt:hello
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function hunt:lang {de: 1}
execute as @a[scores={english=1..}] run function hunt:lang {de: 0}
scoreboard players enable @a jagd_aus
scoreboard players enable @a jagd_an
scoreboard players enable @a hunt_off
scoreboard players enable @a hunt_on
execute as @a[scores={jagd_aus=1..}] run function hunt:hide
execute as @a[scores={hunt_off=1..}] run function hunt:hide
execute as @a[scores={jagd_an=1..}] run function hunt:show
execute as @a[scores={hunt_on=1..}] run function hunt:show
execute as @a[scores={hunt.kills=1..}] unless score @s hunt.kills = @s hunt.seen run function hunt:count
scoreboard players remove #sec hunt.state 1
execute unless score #sec hunt.state matches 1.. run function hunt:second
