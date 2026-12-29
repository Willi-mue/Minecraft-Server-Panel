# Ends the running event and puts everything back: bossbar, extra mobs, loot tables, effects, game rules.
# The game rules get the values they had when the event began (storage events:old).
execute if score #kind events.state matches 0 run return 0
bossbar remove events:night
# No loot from the extra mobs that vanish at dawn
execute as @e[tag=events.mob] run data merge entity @s {DeathLootTable: "minecraft:empty"}
kill @e[tag=events.mob]
kill @e[type=minecraft:item_display,tag=events.star]
execute as @e[tag=events.seen] run data remove entity @s DeathLootTable
tag @e[tag=events.seen] remove events.seen
tag @e[tag=events.new] remove events.new
execute if score #kind events.state matches 1 run function events:sky/off
execute if score #kind events.state matches 2 run effect clear @a darkness
execute if score #kind events.state matches 1..2 run function events:restore/sleep with storage events:old
execute if score #kind events.state matches 4 run function events:restore/tick with storage events:old
scoreboard players set #kind events.state 0
