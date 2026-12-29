function border:restore
function run:hud/remove {id: "border"}
execute as @a run function border:forget
data remove storage border:tmp box
data remove storage border:tmp pos
data remove storage border:tmp map
data remove storage border:tmp origin
data remove storage border:tmp todo
scoreboard objectives remove border.tmp
scoreboard objectives remove border.done
scoreboard objectives remove border.seen
tellraw @s[scores={lang.de=0}] "Growing border: world border and counters removed. You can switch the pack off now."
tellraw @s[scores={lang.de=1}] "Wachsende Grenze: Weltgrenze und Zähler entfernt. Du kannst das Pack jetzt ausschalten."
