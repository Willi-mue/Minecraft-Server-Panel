# Shows the box from corner 1 to #x #y #z for 10 s
scoreboard players operation @s tape.x2 = #x tape.tmp
scoreboard players operation @s tape.y2 = #y tape.tmp
scoreboard players operation @s tape.z2 = #z tape.tmp
scoreboard players set @s tape.show 200
schedule function tape:tick 1t
playsound minecraft:block.tripwire.click_on player @s ~ ~ ~ 0.6 1.6
