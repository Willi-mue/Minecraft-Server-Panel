$execute unless items entity @s container.$(slot) * store success score #hit cursed.state run loot replace entity @s container.$(slot) loot cursed:item
$execute if items entity @s container.$(slot) * if score #hit cursed.state matches 1 run scoreboard players remove #put cursed.state 1
scoreboard players set #hit cursed.state 0
execute store result score #slot cursed.state run data get storage cursed:cart slot
execute store result storage cursed:cart slot int 1 run scoreboard players add #slot cursed.state 1
execute if score #put cursed.state matches 1.. if score #slot cursed.state matches ..26 run function cursed:cart/slot with storage cursed:cart
