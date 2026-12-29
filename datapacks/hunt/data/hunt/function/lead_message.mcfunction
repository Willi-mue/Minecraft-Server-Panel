scoreboard players set @s hunt.lead 2
tellraw @a[scores={lang.de=0}] [{text: "⚔ ", color: "gold"}, {selector: "@s", color: "gold"}, {text: " takes the lead in the mob hunt (", color: "gray"}, {score: {name: "#top", objective: "hunt.state"}, color: "white"}, {text: ")", color: "gray"}]
tellraw @a[scores={lang.de=1}] [{text: "⚔ ", color: "gold"}, {selector: "@s", color: "gold"}, {text: " führt jetzt die Mob-Jagd an (", color: "gray"}, {score: {name: "#top", objective: "hunt.state"}, color: "white"}, {text: ")", color: "gray"}]
