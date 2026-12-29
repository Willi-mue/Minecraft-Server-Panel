# As the player, in the middle of the clicked block
execute unless block ~ ~ ~ #wrench:blocks run return run function wrench:say {en: "The wrench cannot turn this", de: "Das lässt sich nicht drehen"}
execute if block ~ ~ ~ #minecraft:slabs[type=double] run return run function wrench:say {en: "The wrench cannot turn this", de: "Das lässt sich nicht drehen"}
execute if block ~ ~ ~ #wrench:blocks[extended=true] run return run function wrench:say {en: "The wrench cannot turn this", de: "Das lässt sich nicht drehen"}
execute if block ~ ~ ~ #wrench:blocks[type=left] run return run function wrench:say {en: "The wrench cannot turn this", de: "Das lässt sich nicht drehen"}
execute if block ~ ~ ~ #wrench:blocks[type=right] run return run function wrench:say {en: "The wrench cannot turn this", de: "Das lässt sich nicht drehen"}
# These send a short pulse; turned meanwhile, a neighbour could stay switched on
execute if block ~ ~ ~ #wrench:six[powered=true] run return run function wrench:say {en: "The wrench cannot turn this", de: "Das lässt sich nicht drehen"}
execute if block ~ ~ ~ #wrench:partial if function wrench:holds run return run function wrench:say {en: "Something is attached to this block", de: "An diesem Block hängt noch etwas"}

# keep = all other states of the block, "to" follows them
data modify storage wrench:tmp keep set value ""
function wrench:keep_all
execute summon minecraft:item_display run function wrench:id

execute if block ~ ~ ~ #minecraft:slabs[type=bottom] run return run function wrench:set {to: "type=top"}
execute if block ~ ~ ~ #minecraft:slabs run return run function wrench:set {to: "type=bottom"}
execute if block ~ ~ ~ #wrench:blocks[axis=x] run return run function wrench:set {to: "axis=y"}
execute if block ~ ~ ~ #wrench:blocks[axis=y] run return run function wrench:set {to: "axis=z"}
execute if block ~ ~ ~ #wrench:blocks[axis=z] run return run function wrench:set {to: "axis=x"}
execute if block ~ ~ ~ #minecraft:stairs if predicate wrench:sneaking run return run function wrench:flip
execute if block ~ ~ ~ #minecraft:stairs[half=top] run function wrench:keep {state: "half=top"}
execute if block ~ ~ ~ minecraft:crafter run return run function wrench:crafter
# north, east, south, west, then up and down if the block can look there
execute if block ~ ~ ~ #wrench:six[facing=west] run return run function wrench:set {to: "facing=up"}
execute if block ~ ~ ~ minecraft:hopper[facing=west] run return run function wrench:set {to: "facing=down"}
execute if block ~ ~ ~ #wrench:blocks[facing=north] run return run function wrench:set {to: "facing=east"}
execute if block ~ ~ ~ #wrench:blocks[facing=east] run return run function wrench:set {to: "facing=south"}
execute if block ~ ~ ~ #wrench:blocks[facing=south] run return run function wrench:set {to: "facing=west"}
execute if block ~ ~ ~ #wrench:blocks[facing=west] run return run function wrench:set {to: "facing=north"}
execute if block ~ ~ ~ #wrench:blocks[facing=up] run return run function wrench:set {to: "facing=down"}
execute if block ~ ~ ~ #wrench:blocks[facing=down] run return run function wrench:set {to: "facing=north"}
