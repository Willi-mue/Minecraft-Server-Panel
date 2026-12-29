# Lucky fishing, once a second. Luck 10 on the vanilla table: 25 % treasure instead of 5 %, no junk.
# The short effect runs out by itself, also for players who leave, and a longer luck potion comes back after it
effect give @a luck 3 9 true
scoreboard players remove #left events.state 1
execute store result bossbar events:night value run scoreboard players get #left events.state
execute if score #left events.state matches ..0 run function events:fishing/end
