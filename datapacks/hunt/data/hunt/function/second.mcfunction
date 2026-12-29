scoreboard players set #sec hunt.state 20
execute if entity @a[advancements={minecraft:story/enter_the_nether=true}] run scoreboard players set #nether hunt.state 1
execute if entity @a[advancements={minecraft:story/enter_the_end=true}] run scoreboard players set #end hunt.state 1
execute unless score #days hunt.state matches 1.. run function hunt:start
# A day is over at dawn, also when the night was slept away
execute store result score #now hunt.state if predicate hunt:night
execute if score #now hunt.state matches 0 if score #night hunt.state matches 1 run function hunt:dawn
scoreboard players operation #night hunt.state = #now hunt.state
function hunt:hud
function server:hunt/second
execute if data storage hunt:data crown run function hunt:crown/old with storage hunt:data
# @e leaves out dead players. Not during a run: its packs swap whole inventories
execute if score #run hunt.state matches 0 as @e[type=minecraft:player, gamemode=!spectator, scores={hunt.due=1..}] run function hunt:crown/give
