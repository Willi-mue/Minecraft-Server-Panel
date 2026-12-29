# As a player: #level, and #xp = all points from level 0 to here. Not from XpTotal, which enchanting
# does not lower. XpP (0..1) is read in 1/16 points and rounded, because it is a float.
execute store result score #level xpbottle.tmp run experience query @s levels
scoreboard players operation #l xpbottle.tmp = #level xpbottle.tmp
function xpbottle:total
scoreboard players operation #xp xpbottle.tmp = #t xpbottle.tmp
scoreboard players add #l xpbottle.tmp 1
function xpbottle:total
scoreboard players operation #t xpbottle.tmp -= #xp xpbottle.tmp
execute store result storage xpbottle:tmp scale int 16 run scoreboard players get #t xpbottle.tmp
function xpbottle:read_part with storage xpbottle:tmp
scoreboard players add #part xpbottle.tmp 8
scoreboard players operation #part xpbottle.tmp /= #16 xpbottle.tmp
scoreboard players operation #xp xpbottle.tmp += #part xpbottle.tmp
