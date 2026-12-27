function onebag:no_items
data modify storage onebag:bag s set from storage onebag:t o
data modify storage onebag:bag raw set value {inv: [], eq: {}}
data modify storage onebag:t probe set from storage onebag:bag raw
scoreboard players set #on onebag.t 1
tellraw @a[scores={lang.de=0}] [{"text": "✦ ", "color": "gold"}, {"text": "Everybody shares one inventory now! What did not fit lies at your feet.", "color": "yellow"}]
tellraw @a[scores={lang.de=1}] [{"text": "✦ ", "color": "gold"}, {"text": "Ab jetzt teilen sich alle ein Inventar! Was nicht passte, liegt vor deinen Füßen.", "color": "yellow"}]
