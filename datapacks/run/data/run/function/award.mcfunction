# The online players with the most in <obj>; nobody if all have 0
scoreboard players set #max run.tmp 0
$execute as @a run scoreboard players operation #max run.tmp > @s $(obj)
execute if score #max run.tmp matches 0 run return 0
$execute as @a if score @s $(obj) = #max run.tmp run tag @s add run.top
$tellraw @a[scores={lang.de=0}] [{text: "  $(icon) ", color: "gold"}, {text: "$(en): ", color: "gray"}, {selector: "@a[tag=run.top]", color: "gold"}, {text: " (", color: "gray"}, {score: {name: "#max", objective: "run.tmp"}, color: "white"}, {text: " $(unit_en))", color: "gray"}]
$tellraw @a[scores={lang.de=1}] [{text: "  $(icon) ", color: "gold"}, {text: "$(de): ", color: "gray"}, {selector: "@a[tag=run.top]", color: "gold"}, {text: " (", color: "gray"}, {score: {name: "#max", objective: "run.tmp"}, color: "white"}, {text: " $(unit_de))", color: "gray"}]
tag @a remove run.top
