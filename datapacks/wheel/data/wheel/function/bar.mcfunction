execute if score #active wheel.tmp matches 0 if score #now wheel.tmp matches 0 run return run function wheel:bar_off
execute if score #now wheel.tmp matches 0 run scoreboard players operation #max wheel.tmp = #minutes wheel.set
execute if score #now wheel.tmp matches 0 run scoreboard players operation #max wheel.tmp *= #60 wheel.tmp
execute if score #now wheel.tmp matches 0 run scoreboard players operation #value wheel.tmp = #left wheel.tmp
execute if score #now wheel.tmp matches 1.. store result score #max wheel.tmp run data get storage wheel:tmp now.seconds
execute if score #now wheel.tmp matches 1.. run scoreboard players operation #value wheel.tmp = #rest wheel.tmp
execute store result bossbar wheel:en max run scoreboard players get #max wheel.tmp
execute store result bossbar wheel:de max run scoreboard players get #max wheel.tmp
execute store result bossbar wheel:en value run scoreboard players get #value wheel.tmp
execute store result bossbar wheel:de value run scoreboard players get #value wheel.tmp
bossbar set wheel:en players @a[scores={lang.de=0}]
bossbar set wheel:de players @a[scores={lang.de=1}]
