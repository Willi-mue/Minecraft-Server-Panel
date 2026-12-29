execute as @a unless score @s lang.left matches 0 run function onebag:hello
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function onebag:lang {de: 1}
execute as @a[scores={english=1..}] run function onebag:lang {de: 0}
execute unless entity @a run return 0
execute store result score #active onebag.t run function onebag:active
# No bag: who comes back with an old copy loses it, the real items went to somebody else
execute if score #on onebag.t matches 0 as @e[type=minecraft:player, scores={onebag.in=1}] run function onebag:expire
execute if score #on onebag.t matches 0 if score #active onebag.t matches 1 run function onebag:open
execute if score #on onebag.t matches 1 run function onebag:sync
execute if score #on onebag.t matches 1 if score #active onebag.t matches 0 run function onebag:close
