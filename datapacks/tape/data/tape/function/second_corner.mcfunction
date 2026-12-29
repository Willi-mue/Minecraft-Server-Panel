# Refused corners change nothing: corner 1 stays
execute unless score #dim tape.tmp = @s tape.dim run title @s[scores={lang.de=0}] actionbar {text: "Corner 1 is in another dimension. Sneak + right-click clears it", color: "red"}
execute unless score #dim tape.tmp = @s tape.dim run title @s[scores={lang.de=1}] actionbar {text: "Ecke 1 liegt in einer anderen Dimension. Schleichen + Rechtsklick löscht sie", color: "red"}
execute unless score #dim tape.tmp = @s tape.dim run return 0
scoreboard players set #-1 tape.tmp -1
scoreboard players operation #lx tape.tmp = #x tape.tmp
scoreboard players operation #lx tape.tmp -= @s tape.x1
execute if score #lx tape.tmp matches ..-1 run scoreboard players operation #lx tape.tmp *= #-1 tape.tmp
scoreboard players operation #ly tape.tmp = #y tape.tmp
scoreboard players operation #ly tape.tmp -= @s tape.y1
execute if score #ly tape.tmp matches ..-1 run scoreboard players operation #ly tape.tmp *= #-1 tape.tmp
scoreboard players operation #lz tape.tmp = #z tape.tmp
scoreboard players operation #lz tape.tmp -= @s tape.z1
execute if score #lz tape.tmp matches ..-1 run scoreboard players operation #lz tape.tmp *= #-1 tape.tmp
# At most 1000 blocks per axis, so that no number below overflows
scoreboard players set #far tape.tmp 0
execute if score #lx tape.tmp matches 1000.. run scoreboard players set #far tape.tmp 1
execute if score #ly tape.tmp matches 1000.. run scoreboard players set #far tape.tmp 1
execute if score #lz tape.tmp matches 1000.. run scoreboard players set #far tape.tmp 1
execute if score #far tape.tmp matches 1 run title @s[scores={lang.de=0}] actionbar {text: "Too far: at most 1000 blocks in each direction", color: "red"}
execute if score #far tape.tmp matches 1 run title @s[scores={lang.de=1}] actionbar {text: "Zu weit: höchstens 1000 Blöcke je Richtung", color: "red"}
execute if score #far tape.tmp matches 1 run return 0
scoreboard players set @s tape.state 2
function tape:outline
function tape:result
