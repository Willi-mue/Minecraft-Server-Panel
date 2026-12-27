$scoreboard players set #minutes relay.set $(minutes)
# Counts from the next turn on, unless this turn has more left than that
scoreboard players operation #t relay.tmp = #minutes relay.set
scoreboard players operation #t relay.tmp *= #60 relay.tmp
execute if score #left relay.tmp > #t relay.tmp run function relay:rewind
function relay:menu
