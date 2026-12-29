# A player opened a structure chest for the first time (its loot was just rolled): 1 in 10 is cursed.
# Not on peaceful (no mobs, so no free loot either) and not for creative players
execute if entity @s[gamemode=creative] run return 0
execute store result score #diff cursed.state run difficulty
execute if score #diff cursed.state matches 0 run return 0
execute store result score #roll cursed.state run random value 1..10
execute if score #next cursed.state matches 1 run scoreboard players set #roll cursed.state 1
execute unless score #roll cursed.state matches 1 run return 0
# Where is it? The first chest in the line of sight
scoreboard players set #ray cursed.state 70
$execute at @s anchored eyes positioned ^ ^ ^ run function cursed:ray {place: "$(place)"}
