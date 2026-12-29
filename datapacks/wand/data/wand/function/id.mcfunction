# The block's item is what Silk Touch drops: commands cannot read a block's name
loot replace entity @s contents mine ~ ~ ~ minecraft:netherite_pickaxe[minecraft:enchantments={"minecraft:silk_touch": 1}]
data modify storage wand:tmp row.id set from entity @s item.id
kill @s
