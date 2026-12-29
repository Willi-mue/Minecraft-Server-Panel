scoreboard objectives remove nightly.kills
scoreboard objectives remove nightly.deaths
scoreboard objectives remove nightly.walk
scoreboard objectives remove nightly.sprint
scoreboard objectives remove nightly.lk
scoreboard objectives remove nightly.ld
scoreboard objectives remove nightly.lw
scoreboard objectives remove nachtbilanz
scoreboard objectives remove lastnight
scoreboard objectives remove nightly.tmp
data remove storage nightly:last r
tellraw @s[scores={lang.de=0}] "Night report: counters removed. You can switch the pack off now."
tellraw @s[scores={lang.de=1}] "Nachtbilanz: Zähler entfernt. Du kannst das Pack jetzt ausschalten."
