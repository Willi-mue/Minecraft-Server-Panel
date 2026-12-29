# As the player, every tick while the tape is "used" (its consumable never finishes), or on a click on a
# cover, which a held button repeats every 4 ticks: only the first one counts
advancement revoke @s only tape:use
execute store result score #now tape.tmp run time query gametime
scoreboard players operation #since tape.tmp = #now tape.tmp
scoreboard players operation #since tape.tmp -= @s tape.last
scoreboard players operation @s tape.last = #now tape.tmp
execute if score #since tape.tmp matches 0..5 run return 0
execute if predicate tape:sneaking run return run function tape:clear
function tape:look {then: "corner", step: 0.02, per_block: 50}
