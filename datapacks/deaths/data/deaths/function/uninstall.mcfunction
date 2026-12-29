scoreboard objectives remove deaths.n
scoreboard objectives remove deaths.cause
scoreboard objectives remove deaths.t
scoreboard objectives remove deaths.tmp
tellraw @s[scores={lang.de=0}] "Death messages: counters removed. You can switch the pack off now."
tellraw @s[scores={lang.de=1}] "Todesbote: Zähler entfernt. Du kannst das Pack jetzt ausschalten."
