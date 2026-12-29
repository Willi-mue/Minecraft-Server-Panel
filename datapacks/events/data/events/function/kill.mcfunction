# Reward of the advancement events:kill (every kill of a player): it is granted again on the next kill
advancement revoke @s only events:kill
execute if score #kind events.state matches 1..3 run experience add @s 5 points
execute if score #kind events.state matches 1 run scoreboard players add #bm events.state 1
function server:events/kill
