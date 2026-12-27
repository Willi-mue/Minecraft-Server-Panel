bossbar remove lives:left
tag @a remove lives.last
scoreboard objectives remove lives
scoreboard objectives remove leben
scoreboard objectives remove lives.died
scoreboard objectives remove lives.task
scoreboard objectives remove lives.set
scoreboard objectives remove lives.tmp
tellraw @s "Lives: counters removed. You can switch the pack off now."
