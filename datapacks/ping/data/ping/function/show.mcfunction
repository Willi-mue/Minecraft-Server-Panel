# As a player
execute if score @s ping.ms matches ..79 run scoreboard players display numberformat @s ping.ms fixed [{score: {name: "@s", objective: "ping.ms"}, color: "green"}, {text: " ms", color: "green"}]
execute if score @s ping.ms matches 80..149 run scoreboard players display numberformat @s ping.ms fixed [{score: {name: "@s", objective: "ping.ms"}, color: "yellow"}, {text: " ms", color: "yellow"}]
execute if score @s ping.ms matches 150..249 run scoreboard players display numberformat @s ping.ms fixed [{score: {name: "@s", objective: "ping.ms"}, color: "gold"}, {text: " ms", color: "gold"}]
execute if score @s ping.ms matches 250.. run scoreboard players display numberformat @s ping.ms fixed [{score: {name: "@s", objective: "ping.ms"}, color: "red"}, {text: " ms", color: "red"}]
