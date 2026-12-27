# Thrown or dropped by a death within the last ticks
execute if score #fresh onebag.t matches 0 run function onebag:find_fresh
$execute as @e[type=minecraft:item, tag=onebag.fresh] if items entity @s contents $(id) run function onebag:take_item
