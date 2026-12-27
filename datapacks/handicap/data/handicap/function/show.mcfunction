# As the player who ran /trigger handicap
scoreboard players set @s handicap 0
tellraw @s[scores={lang.de=0}] [{"text": "✖ ", "color": "gold"}, {"text": "Your handicaps:", "color": "yellow"}]
tellraw @s[scores={lang.de=1}] [{"text": "✖ ", "color": "gold"}, {"text": "Deine Handicaps:", "color": "yellow"}]
function handicap:list
function handicap:count
execute if score #n hc.tmp matches 0 run tellraw @s[scores={lang.de=0}] {text: "  none (yet)", color: "gray"}
execute if score #n hc.tmp matches 0 run tellraw @s[scores={lang.de=1}] {text: "  (noch) keine", color: "gray"}
execute store result score #active hc.tmp run function handicap:active
execute if score #active hc.tmp matches 0 run tellraw @s[scores={lang.de=0}] {text: "  Waiting for the run to start: /trigger run", color: "gray"}
execute if score #active hc.tmp matches 0 run tellraw @s[scores={lang.de=1}] {text: "  Wartet auf den Start des Runs: /trigger run", color: "gray"}
