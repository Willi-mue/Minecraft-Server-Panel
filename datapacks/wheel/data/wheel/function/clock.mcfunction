# Once per second
scoreboard players set #tick wheel.tmp 0
execute as @a run function wheel:attributes
execute unless entity @a run return 0
# A running event also ends while a run is paused
execute if score #now wheel.tmp matches 1.. run function wheel:second
# Left over in chunks that were not loaded when their event or spin ended
execute if score #spin wheel.tmp matches 0 run kill @e[tag=wheel.part]
execute if score #now wheel.tmp matches 0 as @e[tag=wheel.temp] at @s run function wheel:vanish
execute store result score #active wheel.tmp run function wheel:active
execute if score #active wheel.tmp matches 1 if score #spin wheel.tmp matches 0 run scoreboard players remove #left wheel.tmp 1
# The last three seconds
execute if score #active wheel.tmp matches 1 if score #spin wheel.tmp matches 0 if score #left wheel.tmp matches 1..3 as @a at @s run playsound minecraft:block.note_block.hat master @s ~ ~ ~ 1 0.7
execute if score #active wheel.tmp matches 1 if score #left wheel.tmp matches ..0 run function wheel:spin
function wheel:bar
