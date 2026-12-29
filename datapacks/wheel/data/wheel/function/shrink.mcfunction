execute as @e[tag=wheel.part] run data merge entity @s {start_interpolation: 0, interpolation_duration: 8, transformation: {translation: [0f, 0f, 0f], scale: [0f, 0f, 0f]}}
execute as @a at @s run playsound minecraft:block.beacon.deactivate master @s ~ ~ ~ 0.5 1.8
