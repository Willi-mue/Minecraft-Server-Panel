function relay:pick
execute if entity @a[tag=relay.next, tag=relay.run] run return 0
execute unless entity @a[tag=relay.next] run return 0
tellraw @a[scores={lang.de=0}] [{"text": "➜ ", "color": "gold"}, {"selector": "@a[tag=relay.next]", "color": "gold"}, {"text": " takes over in 10 seconds!", "color": "yellow"}]
tellraw @a[scores={lang.de=1}] [{"text": "➜ ", "color": "gold"}, {"selector": "@a[tag=relay.next]", "color": "gold"}, {"text": " übernimmt in 10 Sekunden!", "color": "yellow"}]
execute as @a at @s run playsound minecraft:block.note_block.bell master @s ~ ~ ~ 1 1
