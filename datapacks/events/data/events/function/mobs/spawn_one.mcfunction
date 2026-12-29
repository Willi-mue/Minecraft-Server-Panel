# Cap: never more extra mobs than #cap (a blood moon 30, a fog night 12), so the count cannot run away
execute store result score #cnt events.state if entity @e[tag=events.mob]
execute if score #cnt events.state < #cap events.state store result storage events:spawn dx int 1 run random value -24..24
execute if score #cnt events.state < #cap events.state store result storage events:spawn dz int 1 run random value -24..24
execute if score #cnt events.state < #cap events.state run function events:mobs/try with storage events:spawn
