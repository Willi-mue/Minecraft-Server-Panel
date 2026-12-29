scoreboard players operation #top hunt.state = @s hunt.points
execute unless score @s hunt.lead matches 1.. at @s run function hunt:leader
# Below 3 points nobody can win: no message yet
execute if score @s hunt.lead matches 1 if score #top hunt.state matches 3.. run function hunt:lead_message
