# As the player: edges of the world border in half blocks. Commands tell its width, not its centre: that is
# 0 0 or what the pack "border" chose.
# shortcut: with a centre set by hand the border is not checked, read it when a command can
scoreboard players set #x0 wand.tmp 0
scoreboard players set #z0 wand.tmp 0
execute if dimension minecraft:overworld store result score #x0 wand.tmp run data get storage border:tmp pos.x 2
execute if dimension minecraft:overworld store result score #z0 wand.tmp run data get storage border:tmp pos.z 2
execute if dimension minecraft:the_nether store result score #x0 wand.tmp run data get storage border:tmp pos.nx 2
execute if dimension minecraft:the_nether store result score #z0 wand.tmp run data get storage border:tmp pos.nz 2
scoreboard players operation #x1 wand.tmp = #x0 wand.tmp
scoreboard players operation #z1 wand.tmp = #z0 wand.tmp
execute store result score #width wand.tmp run worldborder get
scoreboard players operation #x0 wand.tmp -= #width wand.tmp
scoreboard players operation #z0 wand.tmp -= #width wand.tmp
scoreboard players operation #x1 wand.tmp += #width wand.tmp
scoreboard players operation #z1 wand.tmp += #width wand.tmp
# A player outside these edges: the centre must be another one
scoreboard players set #border wand.tmp 0
execute at @s summon minecraft:marker run function wand:read
execute if score #x wand.tmp >= #x0 wand.tmp if score #x wand.tmp <= #x1 wand.tmp if score #z wand.tmp >= #z0 wand.tmp if score #z wand.tmp <= #z1 wand.tmp run scoreboard players set #border wand.tmp 1
