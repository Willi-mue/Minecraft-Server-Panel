# Sneak + right-click with a glass bottle on an enchanting table does nothing in vanilla, so no
# trigger fires. While a sneaking player with a bottle aims at a table, an invisible interaction
# entity covers it; clicking it fires player_interacted_with_entity. It stays as long as somebody
# aims at it (a new entity every tick would swallow the click).
tag @e[type=minecraft:interaction, tag=xpbottle.target] remove xpbottle.keep
execute as @a[gamemode=!spectator, predicate=xpbottle:sneaking] if items entity @s weapon.mainhand minecraft:glass_bottle at @s anchored eyes positioned ^ ^ ^ run function xpbottle:aim
kill @e[type=minecraft:interaction, tag=xpbottle.target, tag=!xpbottle.keep]
