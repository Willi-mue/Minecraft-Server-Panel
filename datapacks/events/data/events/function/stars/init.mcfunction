# The new star itself: a glowing nether star that faces every viewer; its score = ticks to live
data merge entity @s {Tags: ["events.star"], item: {id: "minecraft:nether_star", count: 1}, billboard: "center", brightness: {sky: 15, block: 15}, view_range: 4.0f, teleport_duration: 1, transformation: {left_rotation: [0f, 0f, 0f, 1f], right_rotation: [0f, 0f, 0f, 1f], translation: [0f, 0f, 0f], scale: [3f, 3f, 3f]}}
tp @s ~ ~ ~ ~ ~
scoreboard players set @s events.state 25
