# Runs every tick per player, so one cheap comparison: `set` succeeds only if the value is different
function onebag:read
execute store success score #d onebag.t run data modify storage onebag:t probe set from storage onebag:t now
execute if score #d onebag.t matches 0 run return 0
data modify storage onebag:t probe set from storage onebag:bag raw
execute if score #dirty onebag.t matches 0 run function onebag:begin
data modify storage onebag:t o set from storage onebag:bag s
function onebag:scan
