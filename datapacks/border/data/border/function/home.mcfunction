# As a player: to a safe spot at the start, else on top of its middle
$execute in minecraft:overworld positioned $(x) 0 $(z) store success score #ok border.tmp run spreadplayers ~ ~ 0 6 false @s
$execute if score #ok border.tmp matches 0 in minecraft:overworld positioned $(x) 0 $(z) positioned over motion_blocking run tp @s ~ ~ ~
