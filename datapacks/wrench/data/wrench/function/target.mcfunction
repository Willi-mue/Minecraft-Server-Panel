# Keep the click target on this block, or put one there (slightly bigger than the block)
execute as @e[type=minecraft:interaction, tag=wrench.target, distance=..0.05] run return run tag @s add wrench.keep
summon minecraft:interaction ~ ~ ~ {width: 1.02f, height: 1.02f, response: 1b, Tags: ["wrench.target", "wrench.keep"]}
