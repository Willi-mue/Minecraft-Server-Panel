$item replace entity 6f6e6562-6167-4000-8000-000000000001 contents from entity @s $(slot)
data modify storage onebag:t v set from entity 6f6e6562-6167-4000-8000-000000000001 item
execute unless function onebag:match run return 0
$execute if score #v onebag.t matches 0 run return run item replace entity @s $(slot) with minecraft:air
execute store result entity 6f6e6562-6167-4000-8000-000000000001 item.count int 1 run scoreboard players get #v onebag.t
$item replace entity @s $(slot) from entity 6f6e6562-6167-4000-8000-000000000001 contents
