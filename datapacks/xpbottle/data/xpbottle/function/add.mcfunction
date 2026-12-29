# Adds #a points: works out the new level and sets it, because "experience add" sums floats and can
# end just below a level. #l = highest level whose total is not above #goal, bit by bit.
function xpbottle:read
scoreboard players operation #goal xpbottle.tmp = #xp xpbottle.tmp
scoreboard players operation #goal xpbottle.tmp += #a xpbottle.tmp
scoreboard players set #l xpbottle.tmp 0
function xpbottle:step {n: 8192}
function xpbottle:step {n: 4096}
function xpbottle:step {n: 2048}
function xpbottle:step {n: 1024}
function xpbottle:step {n: 512}
function xpbottle:step {n: 256}
function xpbottle:step {n: 128}
function xpbottle:step {n: 64}
function xpbottle:step {n: 32}
function xpbottle:step {n: 16}
function xpbottle:step {n: 8}
function xpbottle:step {n: 4}
function xpbottle:step {n: 2}
function xpbottle:step {n: 1}
function xpbottle:total
scoreboard players operation #goal xpbottle.tmp -= #t xpbottle.tmp
execute store result storage xpbottle:tmp level int 1 run scoreboard players get #l xpbottle.tmp
execute store result storage xpbottle:tmp points int 1 run scoreboard players get #goal xpbottle.tmp
function xpbottle:set with storage xpbottle:tmp
