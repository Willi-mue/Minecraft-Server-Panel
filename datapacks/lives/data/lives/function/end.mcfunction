# The last life is gone. The run pack ends the run as the player who died last
scoreboard players set #end lives.tmp 0
tellraw @a[scores={lang.de=0}] [{"text": "❤ ", "color": "red"}, {"text": "That was the last life!", "color": "red"}]
tellraw @a[scores={lang.de=1}] [{"text": "❤ ", "color": "red"}, {"text": "Das war das letzte Leben!", "color": "red"}]
# That player may have left in this very tick
execute unless entity @a[tag=lives.last] run tag @r add lives.last
execute as @a[tag=lives.last, limit=1] run function #lives:over
tag @a remove lives.last
