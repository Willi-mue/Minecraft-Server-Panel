# Every 45 to 75 s, near one random player under the open sky
execute store result score #fall events.state run random value 45..75
execute as @r[predicate=events:open_sky] at @s run function events:stars/drop
