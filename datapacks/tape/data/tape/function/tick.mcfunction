# Every tick, only while somebody holds a tape or sees an outline
tag @e[type=minecraft:interaction, tag=tape.cover] add tape.old
execute as @a[tag=tape.hold] at @s run function tape:aim
kill @e[type=minecraft:interaction, tag=tape.old]
execute as @a[scores={tape.show=1..}] at @s run function tape:show
execute if entity @a[tag=tape.hold] run return run schedule function tape:tick 1t
execute if entity @a[scores={tape.show=1..}] run schedule function tape:tick 1t
