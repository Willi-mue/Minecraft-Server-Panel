# Every tick while the relay is on
execute as @a[tag=!relay.in, gamemode=!creative, gamemode=!spectator] at @s run function relay:enroll
# Took part in an earlier relay and was away since then: gets a new place, their own items are still put away
execute as @a[tag=relay.in] unless score @s relay.id matches 1.. run function relay:number
gamemode spectator @a[tag=relay.w, gamemode=!spectator]
scoreboard players remove @a[tag=relay.new] relay.wait 1
execute as @a[tag=relay.new, scores={relay.wait=..0}] at @s run function relay:stow
# The copy of the runner is what the next one gets if the runner leaves the server.
# shortcut: something dropped or stored in the very tick of leaving exists twice, a data pack hears of leaving too late
execute if score #hand relay.tmp matches 0 as @a[tag=relay.run] at @s run function relay:snap
execute if score #hand relay.tmp matches 1.. as @a[tag=relay.run] at @s run function relay:snap_items {to: "body"}
# Whoever leaves drops the items on the cursor and in a crafting grid (vanilla): not in the copy any more
execute unless entity @a[tag=relay.run] run data modify storage relay:bag body.x set value []
execute if score #hand relay.tmp matches 2.. run scoreboard players remove #hand relay.tmp 1
execute if score #hand relay.tmp matches 1 run function relay:finish
execute as @a[tag=relay.food] run function relay:food
scoreboard players add #tick relay.tmp 1
execute if score #tick relay.tmp matches 20.. run function relay:clock
