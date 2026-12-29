# Keep the click target on this table, or put one there (slightly bigger than the table)
execute as @e[type=minecraft:interaction, tag=xpbottle.target, distance=..0.05] run return run tag @s add xpbottle.keep
summon minecraft:interaction ~ ~ ~ {width: 1.02f, height: 0.78f, response: 1b, Tags: ["xpbottle.target", "xpbottle.keep"]}
