scoreboard players operation #f run.tmp = #dragon run.best
function run:format_to {to: "record"}
tellraw @s[scores={lang.de=0}] [{text: "  ★ ", color: "gold"}, {text: "Record: ", color: "gray"}, {nbt: "record", storage: "run:data", interpret: true, color: "white"}]
tellraw @s[scores={lang.de=1}] [{text: "  ★ ", color: "gold"}, {text: "Rekord: ", color: "gray"}, {nbt: "record", storage: "run:data", interpret: true, color: "white"}]
