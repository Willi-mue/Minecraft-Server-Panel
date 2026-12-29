# #add points for @s. Only more points than the leader take the lead: in a tie the first one stays ahead
scoreboard players operation @s hunt.points += #add hunt.state
scoreboard players operation @s hunt.total += #add hunt.state
execute if score @s hunt.points > #top hunt.state run function hunt:lead
