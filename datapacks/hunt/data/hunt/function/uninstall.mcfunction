# hunt.wins, hunt.total, hunt.crown (hall of fame), the number of the round and the crown stay
team remove hunt.show
scoreboard objectives remove jagd_aus
scoreboard objectives remove jagd_an
scoreboard objectives remove hunt_off
scoreboard objectives remove hunt_on
scoreboard objectives remove hunt.hide
scoreboard objectives remove hunt.points
scoreboard objectives remove hunt.kills
scoreboard objectives remove hunt.seen
scoreboard objectives remove hunt.lead
scoreboard objectives remove hunt.due
scoreboard objectives remove hunt.state
data remove storage hunt:data overworld
data remove storage hunt:data nether
data remove storage hunt:data end
data remove storage hunt:data pool
data remove storage hunt:data max
data remove storage hunt:data i
data remove storage hunt:data mob
data remove storage hunt:data days
data remove storage hunt:data leader
data remove storage hunt:data text
data remove storage hunt:data won
tellraw @s[scores={lang.de=0}] "Mob hunt: round ended, wins and the crown stay. You can switch the pack off now."
tellraw @s[scores={lang.de=1}] "Mob-Jagd: Runde beendet, Siege und Krone bleiben. Du kannst das Pack jetzt ausschalten."
