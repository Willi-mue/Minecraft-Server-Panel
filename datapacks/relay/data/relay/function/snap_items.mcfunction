# As and at a player: all items -> relay:bag {to}: inv, eq (armor, off hand), x (cursor, crafting grid)
data modify storage relay:tmp e set from entity @s
$data modify storage relay:bag $(to).inv set from storage relay:tmp e.Inventory
$data remove storage relay:bag $(to).eq
$data modify storage relay:bag $(to).eq set from storage relay:tmp e.equipment
$data modify storage relay:bag $(to).x set value []
$execute if items entity @s player.cursor * run function relay:loose {to: "$(to)", slot: "player.cursor"}
$execute if items entity @s player.crafting.0 * run function relay:loose {to: "$(to)", slot: "player.crafting.0"}
$execute if items entity @s player.crafting.1 * run function relay:loose {to: "$(to)", slot: "player.crafting.1"}
$execute if items entity @s player.crafting.2 * run function relay:loose {to: "$(to)", slot: "player.crafting.2"}
$execute if items entity @s player.crafting.3 * run function relay:loose {to: "$(to)", slot: "player.crafting.3"}
