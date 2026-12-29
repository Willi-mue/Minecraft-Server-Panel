# Runs the function at the block the player looks at, within reach
$execute store result score #steps tape.tmp run attribute @s minecraft:block_interaction_range get $(per_block)
$execute at @s anchored eyes positioned ^ ^ ^ run return run function tape:ray {then: "$(then)", step: $(step)}
