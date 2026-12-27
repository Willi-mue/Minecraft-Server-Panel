# Back from being dead or offline: overwrite the old copies
execute if score #dirty onebag.t matches 0 run function onebag:begin
function onebag:touch_all
scoreboard players set @a[scores={onebag.in=1, onebag.up=1}] onebag.left 0
