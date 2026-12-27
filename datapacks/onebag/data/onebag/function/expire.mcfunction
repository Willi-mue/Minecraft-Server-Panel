function onebag:empty
scoreboard players set @s onebag.in 0
tellraw @s[scores={lang.de=0}] [{"text": "✦ ", "color": "gold"}, {"text": "The shared inventory is over, somebody else kept the items.", "color": "yellow"}]
tellraw @s[scores={lang.de=1}] [{"text": "✦ ", "color": "gold"}, {"text": "Das gemeinsame Inventar ist vorbei, jemand anderes hat die Items behalten.", "color": "yellow"}]
