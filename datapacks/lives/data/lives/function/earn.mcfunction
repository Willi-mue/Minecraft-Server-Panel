# From lives:task/*, as the player who did it: {id, n lives, en, de}. Once per run for the whole team
execute unless function lives:active run return 0
execute if score #lives lives.tmp matches ..0 run return 0
execute if score #gain lives.set matches 0 run return 0
$execute if score #$(id) lives.task matches 1 run return 0
$scoreboard players set #$(id) lives.task 1
scoreboard players set #used lives.tmp 1
# Never above the maximum, but a start above it is kept
scoreboard players operation #old lives.tmp = #lives lives.tmp
$scoreboard players operation #lives lives.tmp += #gain$(n) lives.tmp
scoreboard players operation #cap lives.tmp = #max lives.set
scoreboard players operation #cap lives.tmp > #old lives.tmp
scoreboard players operation #lives lives.tmp < #cap lives.tmp
$tellraw @a[scores={lang.de=0}] [{"text": "❤ ", "color": "red"}, {"selector": "@s", "color": "gold"}, {"text": ": ", "color": "gray"}, {"text": "$(en)", "color": "yellow"}, {"text": ". Lives now: ", "color": "gray"}, {"score": {"name": "#lives", "objective": "lives.tmp"}, "color": "white"}]
$tellraw @a[scores={lang.de=1}] [{"text": "❤ ", "color": "red"}, {"selector": "@s", "color": "gold"}, {"text": ": ", "color": "gray"}, {"text": "$(de)", "color": "yellow"}, {"text": ". Leben jetzt: ", "color": "gray"}, {"score": {"name": "#lives", "objective": "lives.tmp"}, "color": "white"}]
function lives:bar
execute as @a at @s run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1.2
advancement grant @s only server:lives/earn
