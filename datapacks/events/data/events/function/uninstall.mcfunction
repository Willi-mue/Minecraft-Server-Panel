# Before switching the pack off: ends a running event (bossbar, mobs, loot tables, effects, game rules),
# then removes the state. Lang objectives stay: other packs use them too.
function events:stop
schedule clear events:summary
scoreboard objectives remove events.state
data remove storage events:old sleep
data remove storage events:old tick
data remove storage events:spawn dx
data remove storage events:spawn dz
data remove storage events:star s
tellraw @s[scores={lang.de=0}] {text: "Events: state removed. You can switch the pack off now.", color: "gray"}
tellraw @s[scores={lang.de=1}] {text: "Ereignisse: Zustand entfernt. Du kannst das Pack jetzt ausschalten.", color: "gray"}
