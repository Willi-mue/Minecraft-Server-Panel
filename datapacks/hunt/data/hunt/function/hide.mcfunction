scoreboard players set @s jagd_aus 0
scoreboard players set @s hunt_off 0
scoreboard players set @s hunt.hide 1
team leave @s[team=hunt.show]
tellraw @s[scores={lang.de=0}] [{text: "Mob hunt list hidden. ", color: "gray"}, {text: "[Show]", color: "green", click_event: {action: "run_command", command: "trigger hunt_on"}, hover_event: {action: "show_text", value: "/trigger hunt_on"}}]
tellraw @s[scores={lang.de=1}] [{text: "Liste der Mob-Jagd ausgeblendet. ", color: "gray"}, {text: "[Einblenden]", color: "green", click_event: {action: "run_command", command: "trigger jagd_an"}, hover_event: {action: "show_text", value: "/trigger jagd_an"}}]
