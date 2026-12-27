# Once per second
scoreboard players set #tick hc.tmp 0
execute as @a run function handicap:attributes
execute store result score #active hc.tmp run function handicap:active
execute if score #active hc.tmp matches 0 run return run bossbar set handicap:next players
execute unless entity @a run return 0
execute as @a[gamemode=!spectator, gamemode=!creative] at @s run function handicap:second
scoreboard players remove #left hc.tmp 1
execute if score #left hc.tmp matches ..0 run function handicap:roll
# The bar runs empty until the next roll
scoreboard players operation #total hc.tmp = #minutes hc.set
scoreboard players operation #total hc.tmp *= #60 hc.tmp
execute store result bossbar handicap:next max run scoreboard players get #total hc.tmp
execute store result bossbar handicap:next value run scoreboard players get #left hc.tmp
bossbar set handicap:next players @a
