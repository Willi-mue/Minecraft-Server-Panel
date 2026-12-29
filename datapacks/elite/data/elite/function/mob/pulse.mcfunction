# Twice a second for every elite: `events` gives monsters another loot table in a blood moon and removes it at
# dawn. events.seen keeps it away from this one, the check repairs what its cleanup took
tag @s add events.seen
execute unless data entity @s {DeathLootTable: "elite:loot"} run data modify entity @s DeathLootTable set value "elite:loot"
# Fighting = it hunts a player or was just hit by one
scoreboard players set #f elite.state 0
execute on target if entity @s[type=minecraft:player] run scoreboard players set #f elite.state 1
execute on attacker if entity @s[type=minecraft:player] run scoreboard players set #f elite.state 1
execute if score #f elite.state matches 1 run function elite:bar/fight
