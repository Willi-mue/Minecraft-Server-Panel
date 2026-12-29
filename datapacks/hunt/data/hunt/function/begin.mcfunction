scoreboard objectives remove hunt.kills
$scoreboard objectives add hunt.kills minecraft.killed:minecraft.$(mob)
function hunt:title
$tellraw @a[scores={lang.de=0}] [{text: "⚔ ", color: "gold"}, {text: "Mob hunt, round ", color: "yellow"}, {score: {name: "#round", objective: "hunt.wins"}, color: "yellow"}, {text: ": wanted is ", color: "yellow"}, {translate: "entity.minecraft.$(mob)", color: "red", bold: true}]
$tellraw @a[scores={lang.de=1}] [{text: "⚔ ", color: "gold"}, {text: "Mob-Jagd, Runde ", color: "yellow"}, {score: {name: "#round", objective: "hunt.wins"}, color: "yellow"}, {text: ": Gesucht ist ", color: "yellow"}, {translate: "entity.minecraft.$(mob)", color: "red", bold: true}]
tellraw @a[scores={lang.de=0}] [{text: "  Whoever kills the most within 3 days gets the crown (at least 3 points). ", color: "gray"}, {text: "[Hide the list]", color: "green", click_event: {action: "run_command", command: "trigger hunt_off"}, hover_event: {action: "show_text", value: "/trigger hunt_off"}}]
tellraw @a[scores={lang.de=1}] [{text: "  Wer in 3 Tagen die meisten erlegt, bekommt die Krone (mindestens 3 Punkte). ", color: "gray"}, {text: "[Liste ausblenden]", color: "green", click_event: {action: "run_command", command: "trigger jagd_aus"}, hover_event: {action: "show_text", value: "/trigger jagd_aus"}}]
execute as @a at @s run playsound minecraft:item.goat_horn.sound.0 master @s ~ ~ ~ 0.4 1
