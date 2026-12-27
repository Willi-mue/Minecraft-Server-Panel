$execute as @a[tag=!relay.in] if data entity @s {UUID: $(owner)} run tag @s add relay.due
