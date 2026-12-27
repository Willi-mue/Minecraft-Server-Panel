$title @a[scores={lang.de=0}] subtitle {text: "$(ent)", color: "white"}
$title @a[scores={lang.de=1}] subtitle {text: "$(det)", color: "white"}
$title @a[scores={lang.de=0}] title {text: "$(en)", color: "$(color)", bold: true}
$title @a[scores={lang.de=1}] title {text: "$(de)", color: "$(color)", bold: true}
$tellraw @a[scores={lang.de=0}] [{text: "✦ ", color: "gold"}, {text: "$(en)", color: "$(color)"}, {text: " – $(ent)", color: "gray"}]
$tellraw @a[scores={lang.de=1}] [{text: "✦ ", color: "gold"}, {text: "$(de)", color: "$(color)"}, {text: " – $(det)", color: "gray"}]
execute if data storage wheel:tmp now{color: "red"} as @a at @s run playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 0.4 1.4
execute unless data storage wheel:tmp now{color: "red"} as @a at @s run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1
# @e: living players only
$execute as @e[type=minecraft:player, gamemode=!spectator] at @s run function wheel:start/$(id)
execute if data storage wheel:tmp now{id: "swap"} run function wheel:swap
$scoreboard players set #rest wheel.tmp $(seconds)
execute if score #rest wheel.tmp matches 0 run return 0
scoreboard players operation #now wheel.tmp = #r wheel.tmp
$bossbar set wheel:en name {text: "$(en)", color: "$(color)"}
$bossbar set wheel:de name {text: "$(de)", color: "$(color)"}
bossbar set wheel:en color white
bossbar set wheel:de color white
execute as @a run function wheel:attributes
