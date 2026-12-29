# Every tick as every player, by the advancement run:hold: a frozen world runs no tick functions, but players
# still tick. Once the wait is over the advancement is not taken away again, so this costs nothing
execute unless score #hold run.state matches 1 run return run function run:hold/off
advancement revoke @s only run:hold
function run:player
# Operators may prepare things in creative or spectator mode
execute if entity @s[gamemode=creative] run return run function run:hold/off
execute if entity @s[gamemode=spectator] run return run function run:hold/off
# Dead: hold them where they respawn
execute if entity @s[nbt={Health: 0.0f}] run return run scoreboard players reset @s run.x
execute unless score @s run.x matches -2147483648.. run function run:hold/on
execute store result storage run:hold x double 0.01 run scoreboard players get @s run.x
execute store result storage run:hold z double 0.01 run scoreboard players get @s run.z
execute at @s run function run:hold/keep with storage run:hold
effect give @s minecraft:resistance 2 4 true
execute if score #count run.tmp matches 1.. run return 0
title @s times 0 20 5
title @s[scores={lang.de=0}] subtitle {text: "The run has not started yet", color: "yellow"}
title @s[scores={lang.de=1}] subtitle {text: "Der Run hat noch nicht gestartet", color: "yellow"}
title @s[scores={lang.de=0}] title {text: "Please wait", color: "gold", bold: true}
title @s[scores={lang.de=1}] title {text: "Bitte warten", color: "gold", bold: true}
title @s[scores={lang.de=0}] actionbar {text: "Operator: type /function run:start (menu: /trigger run)", color: "yellow"}
title @s[scores={lang.de=1}] actionbar {text: "Admin: /function run:start eingeben (Menü: /trigger run)", color: "yellow"}
