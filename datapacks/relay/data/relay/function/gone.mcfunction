# Once per second while the runner is not on the server: 15 seconds to come back
execute unless entity @a[tag=relay.w] run return 0
scoreboard players add #gone relay.tmp 1
execute if score #gone relay.tmp matches 1 run tellraw @a[scores={lang.de=0}] [{"text": "➜ ", "color": "gold"}, {"text": "The runner left. The next one takes over in 15 seconds.", "color": "yellow"}]
execute if score #gone relay.tmp matches 1 run tellraw @a[scores={lang.de=1}] [{"text": "➜ ", "color": "gold"}, {"text": "Der Läufer ist weg. In 15 Sekunden übernimmt der Nächste.", "color": "yellow"}]
execute if score #gone relay.tmp matches ..15 run return 0
effect give @a[tag=relay.w] minecraft:instant_health 1 10 true
scoreboard players set #hand relay.tmp 3
