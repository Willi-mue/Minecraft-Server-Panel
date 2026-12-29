# The trigger does not tell where the door is: follow the line of sight in 0.05 block steps, one
# block farther than the reach (the server allows that much)
execute store result score @s doubledoor.tmp run attribute @s minecraft:block_interaction_range get 20
scoreboard players add @s doubledoor.tmp 20
$execute at @s anchored eyes positioned ^ ^ ^ run function doubledoor:ray {open: "$(open)", other: "$(other)"}
