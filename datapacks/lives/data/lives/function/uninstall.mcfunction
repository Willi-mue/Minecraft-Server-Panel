function run:hud/remove {id: "lives"}
data remove storage lives:tmp color
tag @a remove lives.last
scoreboard objectives remove lives
scoreboard objectives remove leben
scoreboard objectives remove lives.died
scoreboard objectives remove lives.task
scoreboard objectives remove lives.set
scoreboard objectives remove lives.tmp
tellraw @s[scores={lang.de=0}] "Lives: counters removed. You can switch the pack off now."
tellraw @s[scores={lang.de=1}] "Leben: Zähler entfernt. Du kannst das Pack jetzt ausschalten."
