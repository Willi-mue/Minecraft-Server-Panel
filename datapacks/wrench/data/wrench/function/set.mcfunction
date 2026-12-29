$data modify storage wrench:tmp to set value "$(to)"
# setblock empties containers, so everything inside goes through the storage
data remove storage wrench:tmp data
data modify storage wrench:tmp data set from block ~ ~ ~ {}
# Only a piston put into air checks whether it has power
execute if block ~ ~ ~ minecraft:piston run function wrench:lift
execute if block ~ ~ ~ minecraft:sticky_piston run function wrench:lift
function wrench:place with storage wrench:tmp
execute if data storage wrench:tmp data run data modify block ~ ~ ~ {} merge from storage wrench:tmp data
playsound minecraft:block.copper.hit block @a ~ ~ ~ 1 1.4
