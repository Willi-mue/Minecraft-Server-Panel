# One waiting item per tick. {run: 1b} = for the runner, else {owner} = for that player once out of the relay
tag @a remove relay.due
execute if data storage relay:bag due[0].run run tag @a[tag=relay.run] add relay.due
execute unless data storage relay:bag due[0].run run function relay:due_owner with storage relay:bag due[0]
execute as @a[tag=relay.due] if function relay:dead run tag @s remove relay.due
execute as @a[tag=relay.due, limit=1] at @s if function relay:deliver run return run data remove storage relay:bag due[0]
# Nobody there: to the end of the queue
data modify storage relay:bag due append from storage relay:bag due[0]
data remove storage relay:bag due[0]
