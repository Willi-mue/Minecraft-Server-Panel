# As a player who holds their own items: all of them are gains; what finds its slot taken is dropped
execute if score #dirty onebag.t matches 0 run function onebag:begin
scoreboard players add #id onebag.t 1
scoreboard players operation @s onebag.id = #id onebag.t
scoreboard players set @s onebag.in 1
scoreboard players set @s onebag.left 0
function onebag:read
function onebag:no_items
function onebag:scan
function onebag:touch_all
