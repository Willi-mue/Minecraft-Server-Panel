# Plain part for every extra mob: a skeleton needs its bow, then it counts as ours (events.seen: kept in stop)
execute if entity @s[type=minecraft:skeleton] run item replace entity @s weapon.mainhand with minecraft:bow
tag @s remove events.new
tag @s add events.seen
