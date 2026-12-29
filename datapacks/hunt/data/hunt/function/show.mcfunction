scoreboard players set @s jagd_an 0
scoreboard players set @s hunt_on 0
scoreboard players set @s hunt.hide 0
function hunt:hud
tellraw @s[scores={lang.de=0}] {text: "Mob hunt list shown.", color: "gray"}
tellraw @s[scores={lang.de=1}] {text: "Liste der Mob-Jagd eingeblendet.", color: "gray"}
