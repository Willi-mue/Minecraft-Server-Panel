# The clicked leaf has the new state, its partner still the old one. The clicked leaf has already
# swung out of the line of sight, so blocks are compared, not shapes.
# shortcut: an unequal pair in front of the clicked door is taken for it, compare shapes if that ever matters
scoreboard players set #hit doubledoor.tmp 0
$execute if block ~ ~ ~ #doubledoor:doors[open=$(open)] align xyz store result score #hit doubledoor.tmp run function doubledoor:leaf {open: "$(open)", other: "$(other)"}
execute if score #hit doubledoor.tmp matches 1 run return 1
scoreboard players remove @s doubledoor.tmp 1
$execute if score @s doubledoor.tmp matches 1.. positioned ^ ^ ^0.05 run return run function doubledoor:ray {open: "$(open)", other: "$(other)"}
return 0
