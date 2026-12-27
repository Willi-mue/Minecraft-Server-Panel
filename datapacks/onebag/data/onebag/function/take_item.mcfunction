execute if score #r onebag.t matches ..0 run return 0
data modify storage onebag:t v set from entity @s Item
execute unless function onebag:match run return 0
execute if score #v onebag.t matches 0 run return run kill @s
execute store result entity @s Item.count int 1 run scoreboard players get #v onebag.t
