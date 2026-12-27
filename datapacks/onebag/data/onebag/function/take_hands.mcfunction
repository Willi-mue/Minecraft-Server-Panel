# As a player
execute if items entity @s player.cursor * run function onebag:take_hand {slot: "player.cursor"}
execute if items entity @s player.crafting.0 * run function onebag:take_hand {slot: "player.crafting.0"}
execute if items entity @s player.crafting.1 * run function onebag:take_hand {slot: "player.crafting.1"}
execute if items entity @s player.crafting.2 * run function onebag:take_hand {slot: "player.crafting.2"}
execute if items entity @s player.crafting.3 * run function onebag:take_hand {slot: "player.crafting.3"}
