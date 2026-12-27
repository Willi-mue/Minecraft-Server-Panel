# Starts the relay: from the pack "run", or by an operator with /function relay:begin
execute if score #on relay.tmp matches 1 run return 0
execute unless function relay:active run tellraw @a[scores={lang.de=0}] [{"text": "➜ ", "color": "gold"}, {"text": "The relay starts together with the run: /trigger run", "color": "yellow"}]
execute unless function relay:active run tellraw @a[scores={lang.de=1}] [{"text": "➜ ", "color": "gold"}, {"text": "Der Staffellauf startet zusammen mit dem Run: /trigger run", "color": "yellow"}]
execute unless function relay:active run return 0
execute unless entity @a[gamemode=!creative, gamemode=!spectator] run return 0
scoreboard players reset * relay.id
scoreboard players set #id relay.tmp 0
scoreboard players set #cur relay.tmp 0
scoreboard players set #gone relay.tmp 0
scoreboard players set #dead relay.tmp 0
# Random order. The first one gives place and state, everybody starts without items and levels
execute as @a[gamemode=!creative, gamemode=!spectator, sort=random] run function relay:number
execute as @a[scores={relay.id=1}] at @s run function relay:first
execute as @a[tag=!relay.in, gamemode=!creative, gamemode=!spectator] at @s run function relay:enroll
scoreboard players set #on relay.tmp 1
scoreboard players set #hand relay.tmp 6
function relay:rewind
tellraw @a[scores={lang.de=0}] [{"text": "➜ ", "color": "gold"}, {"text": "Relay! One plays, the others watch. Your own items are kept safe and come back at the end.", "color": "yellow"}]
tellraw @a[scores={lang.de=1}] [{"text": "➜ ", "color": "gold"}, {"text": "Staffellauf! Einer spielt, die anderen schauen zu. Eure eigenen Items sind sicher verwahrt und kommen am Ende zurück.", "color": "yellow"}]
