# #t = points from level 0 to level #l (vanilla's formula)
scoreboard players operation #t xpbottle.tmp = #l xpbottle.tmp
execute if score #l xpbottle.tmp matches ..16 run scoreboard players operation #t xpbottle.tmp += #6 xpbottle.tmp
execute if score #l xpbottle.tmp matches ..16 run return run scoreboard players operation #t xpbottle.tmp *= #l xpbottle.tmp
execute if score #l xpbottle.tmp matches ..31 run scoreboard players operation #t xpbottle.tmp *= #5 xpbottle.tmp
execute if score #l xpbottle.tmp matches ..31 run scoreboard players operation #t xpbottle.tmp -= #81 xpbottle.tmp
execute if score #l xpbottle.tmp matches 32.. run scoreboard players operation #t xpbottle.tmp *= #9 xpbottle.tmp
execute if score #l xpbottle.tmp matches 32.. run scoreboard players operation #t xpbottle.tmp -= #325 xpbottle.tmp
scoreboard players operation #t xpbottle.tmp *= #l xpbottle.tmp
execute if score #l xpbottle.tmp matches ..31 run scoreboard players add #t xpbottle.tmp 720
execute if score #l xpbottle.tmp matches 32.. run scoreboard players add #t xpbottle.tmp 4440
scoreboard players operation #t xpbottle.tmp /= #2 xpbottle.tmp
