# A player joined (the same in every pack with chat messages). The first time: German is the default
execute unless score @s lang.left matches 0.. run scoreboard players set @s lang.de 1
scoreboard players set @s lang.left 0
tellraw @s[scores={lang.de=1}] [{text: "Messages on this server are in German. For English, type ", color: "gray"}, {text: "/trigger english", color: "yellow", click_event: {action: "run_command", command: "trigger english"}, hover_event: {action: "show_text", value: "Click to switch to English"}}]
