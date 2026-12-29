scoreboard players set #sec events.state 20
# Players who join during the event see the bossbar too
bossbar set events:night players @a
execute if score #kind events.state matches 1 run function events:blood/second
execute if score #kind events.state matches 2 run function events:fog/second
execute if score #kind events.state matches 5 run function events:fishing/second
execute if score #kind events.state matches 6 run function events:stars/second
