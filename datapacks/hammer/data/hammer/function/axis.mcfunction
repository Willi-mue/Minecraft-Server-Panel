# near / far = the two sides of the block on this axis, as distances along the line of sight
$scoreboard players operation #near hammer.tmp = #c$(a) hammer.tmp
$scoreboard players operation #far hammer.tmp = #c$(a) hammer.tmp
scoreboard players operation #far hammer.tmp %= #64 hammer.tmp
scoreboard players operation #near hammer.tmp -= #far hammer.tmp
$scoreboard players operation #near hammer.tmp -= #e$(a) hammer.tmp
scoreboard players operation #far hammer.tmp = #near hammer.tmp
scoreboard players add #far hammer.tmp 64
scoreboard players operation #near hammer.tmp *= #10000 hammer.tmp
scoreboard players operation #far hammer.tmp *= #10000 hammer.tmp
$scoreboard players operation #near hammer.tmp /= #d$(a) hammer.tmp
$scoreboard players operation #far hammer.tmp /= #d$(a) hammer.tmp
execute if score #near hammer.tmp > #far hammer.tmp run scoreboard players operation #near hammer.tmp >< #far hammer.tmp
$execute if score #near hammer.tmp > #in hammer.tmp run scoreboard players set #axis hammer.tmp $(n)
scoreboard players operation #in hammer.tmp > #near hammer.tmp
scoreboard players operation #out hammer.tmp < #far hammer.tmp
