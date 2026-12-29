# Run this while everybody is online: the copies of offline players cannot be reached
execute unless entity @a run return fail
scoreboard players set #active onebag.t 0
execute if score #on onebag.t matches 1 run function onebag:sync
execute if score #on onebag.t matches 1 run function onebag:close
execute if score #on onebag.t matches 1 run tellraw @s[scores={lang.de=0}] "Shared inventory: somebody has to be alive and in survival mode to take the items. Nothing was removed."
execute if score #on onebag.t matches 1 run tellraw @s[scores={lang.de=1}] "Gemeinsames Inventar: Jemand muss am Leben und im Überlebensmodus sein, um die Items zu bekommen. Nichts wurde entfernt."
execute if score #on onebag.t matches 1 run return 0
scoreboard objectives remove onebag.in
scoreboard objectives remove onebag.left
scoreboard objectives remove onebag.up
scoreboard objectives remove onebag.id
scoreboard objectives remove onebag.t
data remove storage onebag:t probe
tellraw @s[scores={lang.de=0}] "Shared inventory: removed, one player kept the items. You can switch the pack off now."
tellraw @s[scores={lang.de=1}] "Gemeinsames Inventar: entfernt, ein Spieler hat die Items behalten. Du kannst das Pack jetzt ausschalten."
