# Language of the chat messages: lang.de 0 = English, 1 = German (default); lang.left = left the
# server since the last hello; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add lang.left minecraft.custom:minecraft.leave_game
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# Goal, progress and helpers of this week (any player, no op needed)
scoreboard objectives add auftrag trigger
scoreboard objectives add order trigger
# This week: items handed in, seconds online, 1 = in the list `players` (gets the reward)
scoreboard objectives add orders.sum dummy
scoreboard objectives add orders.play dummy
scoreboard objectives add orders.in dummy
# Week whose order the player has been told
scoreboard objectives add orders.seen dummy
# Rewards still to hand out, and how many of them with the extra for the most items. They survive uninstall
scoreboard objectives add orders.due dummy
scoreboard objectives add orders.top dummy
# #on 0 = draw an order, 1 = running, 2 = done; #sum of #goal items; #days left of #len; #week = number of the
# order; #night; #nether / #end = somebody has been there
scoreboard objectives add orders.state dummy
execute unless score #len orders.state matches 1.. run scoreboard players set #len orders.state 7
# What an order can ask for: item or tag, amount per player, name in the messages
data modify storage orders:data overworld set value [{id: "minecraft:wheat", each: 500, de: "Weizen", en: "wheat"}, {id: "minecraft:carrot", each: 400, de: "Karotten", en: "carrots"}, {id: "minecraft:potato", each: 400, de: "Kartoffeln", en: "potatoes"}, {id: "minecraft:beetroot", each: 200, de: "Rote Bete", en: "beetroots"}, {id: "minecraft:sugar_cane", each: 300, de: "Zuckerrohr", en: "sugar cane"}, {id: "minecraft:pumpkin", each: 100, de: "Kürbisse", en: "pumpkins"}, {id: "minecraft:melon_slice", each: 500, de: "Melonenscheiben", en: "melon slices"}, {id: "minecraft:bread", each: 100, de: "Brote", en: "loaves of bread"}, {id: "#minecraft:eggs", each: 60, de: "Eier", en: "eggs"}, {id: "minecraft:leather", each: 40, de: "Leder", en: "leather"}, {id: "#minecraft:wool", each: 100, de: "Wolle (jede Farbe)", en: "wool (any colour)"}, {id: "minecraft:cobblestone", each: 1000, de: "Bruchstein", en: "cobblestone"}, {id: "minecraft:cobbled_deepslate", each: 700, de: "Bruchtiefenschiefer", en: "cobbled deepslate"}, {id: "minecraft:coal", each: 150, de: "Kohle", en: "coal"}, {id: "minecraft:iron_ingot", each: 100, de: "Eisenbarren", en: "iron ingots"}, {id: "minecraft:copper_ingot", each: 150, de: "Kupferbarren", en: "copper ingots"}, {id: "minecraft:redstone", each: 200, de: "Redstone-Staub", en: "redstone dust"}, {id: "minecraft:lapis_lazuli", each: 100, de: "Lapislazuli", en: "lapis lazuli"}, {id: "#minecraft:logs", each: 300, de: "Stämme (jede Holzart)", en: "logs (any wood)"}, {id: "#minecraft:fishes", each: 40, de: "Fische (jede Art, auch gebraten)", en: "fish (any kind, also cooked)"}, {id: "minecraft:rotten_flesh", each: 100, de: "Verrottetes Fleisch", en: "rotten flesh"}, {id: "minecraft:bone", each: 100, de: "Knochen", en: "bones"}, {id: "minecraft:string", each: 80, de: "Fäden", en: "string"}, {id: "minecraft:gunpowder", each: 40, de: "Schwarzpulver", en: "gunpowder"}, {id: "minecraft:spider_eye", each: 30, de: "Spinnenaugen", en: "spider eyes"}, {id: "minecraft:glass", each: 300, de: "Glas", en: "glass"}, {id: "minecraft:stone_bricks", each: 400, de: "Steinziegel", en: "stone bricks"}, {id: "minecraft:bricks", each: 80, de: "Ziegelsteine (Blöcke)", en: "bricks (blocks)"}, {id: "minecraft:bookshelf", each: 15, de: "Bücherregale", en: "bookshelves"}]
data modify storage orders:data nether set value [{id: "minecraft:quartz", each: 150, de: "Netherquarz", en: "nether quartz"}, {id: "minecraft:netherrack", each: 1000, de: "Netherrack", en: "netherrack"}, {id: "minecraft:glowstone_dust", each: 100, de: "Glowstone-Staub", en: "glowstone dust"}, {id: "minecraft:blaze_rod", each: 15, de: "Lohenruten", en: "blaze rods"}]
data modify storage orders:data end set value [{id: "minecraft:end_stone", each: 500, de: "Endstein", en: "end stone"}, {id: "minecraft:chorus_fruit", each: 80, de: "Chorusfrüchte", en: "chorus fruit"}]
schedule function orders:second 1s
