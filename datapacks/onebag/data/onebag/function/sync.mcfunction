# Compare every copy with the bag, merge the changes, send the result to everybody
scoreboard players set #dirty onebag.t 0
execute as @a[scores={onebag.in=1, onebag.left=0}] run function onebag:check
# Only living players match @e. The dead were compared one last time above
scoreboard players set @a onebag.up 0
scoreboard players set @e[type=minecraft:player] onebag.up 1
execute if entity @a[scores={onebag.in=1, onebag.up=1}] run advancement grant @a[scores={onebag.in=1, onebag.left=0, onebag.up=0}] only server:onebag/empty
scoreboard players set @a[scores={onebag.in=1, onebag.left=0, onebag.up=0}] onebag.left 1
execute as @a[gamemode=creative, scores={onebag.in=1, onebag.up=1}] run function onebag:leave
execute as @a[gamemode=spectator, scores={onebag.in=1, onebag.up=1}] run function onebag:leave
execute if score #active onebag.t matches 1 as @a[gamemode=!creative, gamemode=!spectator, scores={onebag.up=1}] unless score @s onebag.in matches 1 run function onebag:join
execute if entity @a[scores={onebag.in=1, onebag.left=1.., onebag.up=1}] run function onebag:renew
execute if score #dirty onebag.t matches 1 run function onebag:finish
data remove storage onebag:t me
