$scoreboard players add #l xpbottle.tmp $(n)
function xpbottle:total
$execute if score #t xpbottle.tmp > #goal xpbottle.tmp run scoreboard players remove #l xpbottle.tmp $(n)
