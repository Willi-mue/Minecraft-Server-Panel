# As a player: free of all handicaps until the next roll
function server:handicap/lucky
function handicap:drop_all
tellraw @a[scores={lang.de=0}] [{text: "★ ", color: "green"}, {selector: "@s", color: "gold"}, {text: " got lucky: ", color: "gray"}, {text: "no handicaps at all", color: "green"}, {text: " until the next roll!", color: "gray"}]
tellraw @a[scores={lang.de=1}] [{text: "★ ", color: "green"}, {selector: "@s", color: "gold"}, {text: " hat Glück: ", color: "gray"}, {text: "gar keine Handicaps", color: "green"}, {text: " bis zur nächsten Runde!", color: "gray"}]
execute at @s run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.7 1.4
