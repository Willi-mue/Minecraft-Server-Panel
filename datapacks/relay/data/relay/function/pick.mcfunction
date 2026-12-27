# relay.next = who comes after #cur in the order, first one again at the end; also the runner if nobody else is there
tag @a remove relay.next
tag @a[tag=relay.in, tag=!relay.new] add relay.cand
execute as @a[tag=relay.cand] if function relay:dead run tag @s remove relay.cand
scoreboard players set #next relay.tmp 2147483647
execute as @a[tag=relay.cand] if score @s relay.id > #cur relay.tmp run scoreboard players operation #next relay.tmp < @s relay.id
execute if score #next relay.tmp matches 2147483647 run scoreboard players operation #next relay.tmp < @a[tag=relay.cand] relay.id
execute as @a[tag=relay.cand] if score @s relay.id = #next relay.tmp run tag @s add relay.next
tag @a remove relay.cand
