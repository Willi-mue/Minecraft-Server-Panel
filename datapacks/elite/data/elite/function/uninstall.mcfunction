# Before switching the pack off: loaded elites become ordinary monsters, then the state goes.
# Lang objectives stay: other packs use them too.
execute as @e[type=#elite:all,tag=elite.mob] run function elite:mob/plain
tag @e[type=#elite:all,tag=elite.seen] remove elite.seen
bossbar remove elite:1
bossbar remove elite:2
bossbar remove elite:3
bossbar remove elite:4
bossbar remove elite:5
scoreboard objectives remove elite.state
scoreboard objectives remove elite.id
scoreboard objectives remove elite.k.zombie
scoreboard objectives remove elite.k.husk
scoreboard objectives remove elite.k.drowned
scoreboard objectives remove elite.k.skeleton
scoreboard objectives remove elite.k.stray
scoreboard objectives remove elite.k.bogged
scoreboard objectives remove elite.k.parched
scoreboard objectives remove elite.k.creeper
scoreboard objectives remove elite.k.spider
scoreboard objectives remove elite.k.cave_spider
scoreboard objectives remove elite.k.wither_skeleton
scoreboard objectives remove elite.k.blaze
scoreboard objectives remove elite.k.hoglin
scoreboard objectives remove elite.k.piglin_brute
data remove storage elite:names list
data remove storage elite:tmp name
data remove storage elite:tmp p
data remove storage elite:tmp i
data remove storage elite:tmp s
tellraw @s[scores={lang.de=0}] {text: "Elite mobs: state removed. You can switch the pack off now.", color: "gray"}
tellraw @s[scores={lang.de=1}] {text: "Elite-Mobs: Zustand entfernt. Du kannst das Pack jetzt ausschalten.", color: "gray"}
