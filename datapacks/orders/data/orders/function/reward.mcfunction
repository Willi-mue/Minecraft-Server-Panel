# One reward per second until none is due. `give` drops what does not fit at the player's feet, for them only
scoreboard players remove @s orders.due 1
tellraw @s[scores={lang.de=0}] [{text: "✉ ", color: "gold"}, {text: "Your reward for the server order!", color: "yellow"}]
tellraw @s[scores={lang.de=1}] [{text: "✉ ", color: "gold"}, {text: "Deine Belohnung für den Server-Auftrag!", color: "yellow"}]
give @s minecraft:diamond 3
give @s minecraft:emerald 16
give @s minecraft:golden_carrot 16
experience add @s 300 points
execute store result score #n orders.state run random value 1..6
execute if score #n orders.state matches 1 run give @s minecraft:golden_apple 3
execute if score #n orders.state matches 2 run give @s minecraft:experience_bottle 24
execute if score #n orders.state matches 3 run give @s minecraft:name_tag 2
execute if score #n orders.state matches 4 run give @s minecraft:ender_pearl 8
execute if score #n orders.state matches 5 run give @s minecraft:enchanted_book[stored_enchantments={mending: 1}]
execute if score #n orders.state matches 6 run give @s minecraft:netherite_scrap 1
execute at @s run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.7 1
execute unless score @s orders.top matches 1.. run return 0
scoreboard players remove @s orders.top 1
give @s minecraft:diamond 3
give @s minecraft:golden_apple 1
tellraw @s[scores={lang.de=0}] {text: "  And a bit extra: nobody handed in more.", color: "gold"}
tellraw @s[scores={lang.de=1}] {text: "  Und ein Extra: Niemand hat mehr abgegeben.", color: "gold"}
