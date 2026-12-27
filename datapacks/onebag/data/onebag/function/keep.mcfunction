scoreboard players set @s onebag.in 0
scoreboard players set #on onebag.t 0
execute as @a[scores={onebag.in=1, onebag.left=0}] run function onebag:empty
scoreboard players set @a[scores={onebag.left=0}] onebag.in 0
data remove storage onebag:bag s
data remove storage onebag:bag raw
tellraw @a[scores={lang.de=0}] [{"text": "✦ ", "color": "gold"}, {"text": "The shared inventory is over. ", "color": "yellow"}, {"selector": "@s", "color": "gold"}, {"text": " keeps the items.", "color": "yellow"}]
tellraw @a[scores={lang.de=1}] [{"text": "✦ ", "color": "gold"}, {"text": "Das gemeinsame Inventar ist vorbei. ", "color": "yellow"}, {"selector": "@s", "color": "gold"}, {"text": " behält die Items.", "color": "yellow"}]
