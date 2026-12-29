item replace entity @s armor.head with minecraft:diamond_helmet[enchantments={"minecraft:protection": 2}]
item replace entity @s armor.chest with minecraft:iron_chestplate[enchantments={"minecraft:protection": 2}]
item replace entity @s armor.legs with minecraft:iron_leggings
item replace entity @s armor.feet with minecraft:iron_boots
execute if entity @s[type=#elite:archer] run item replace entity @s weapon.mainhand with minecraft:bow[enchantments={"minecraft:power": 2}]
execute if entity @s[type=minecraft:drowned] run return run item replace entity @s weapon.mainhand with minecraft:trident
execute unless entity @s[type=#elite:archer] run item replace entity @s weapon.mainhand with minecraft:iron_sword[enchantments={"minecraft:sharpness": 2}]
