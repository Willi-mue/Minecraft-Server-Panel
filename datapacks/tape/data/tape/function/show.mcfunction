# As a player who sees an outline: drawn twice a second, at most 32 steps per edge however big the box is
scoreboard players remove @s tape.show 1
scoreboard players operation #i tape.tmp = @s tape.show
scoreboard players operation #i tape.tmp %= #10 tape.tmp
execute unless score #i tape.tmp matches 9 run return 0
execute store result score #dim tape.tmp run function tape:dim
execute unless score #dim tape.tmp = @s tape.dim run return run scoreboard players set @s tape.show 0
scoreboard players operation #a tape.tmp = @s tape.x1
scoreboard players operation #a tape.tmp < @s tape.x2
scoreboard players operation #b tape.tmp = @s tape.x1
scoreboard players operation #b tape.tmp > @s tape.x2
execute store result storage tape:tmp box.x0 int 1 run scoreboard players get #a tape.tmp
execute store result storage tape:tmp box.x1 int 1 run scoreboard players add #b tape.tmp 1
scoreboard players operation #b tape.tmp -= #a tape.tmp
scoreboard players operation #i tape.tmp = #b tape.tmp
scoreboard players operation #i tape.tmp *= #4 tape.tmp
scoreboard players operation #i tape.tmp < #32 tape.tmp
execute store result storage tape:tmp box.nx int 1 run scoreboard players get #i tape.tmp
scoreboard players operation #b tape.tmp *= #10000 tape.tmp
execute store result storage tape:tmp box.sx double 0.0001 run scoreboard players operation #b tape.tmp /= #i tape.tmp
scoreboard players operation #a tape.tmp = @s tape.y1
scoreboard players operation #a tape.tmp < @s tape.y2
scoreboard players operation #b tape.tmp = @s tape.y1
scoreboard players operation #b tape.tmp > @s tape.y2
execute store result storage tape:tmp box.y0 int 1 run scoreboard players get #a tape.tmp
execute store result storage tape:tmp box.y1 int 1 run scoreboard players add #b tape.tmp 1
scoreboard players operation #b tape.tmp -= #a tape.tmp
scoreboard players operation #i tape.tmp = #b tape.tmp
scoreboard players operation #i tape.tmp *= #4 tape.tmp
scoreboard players operation #i tape.tmp < #32 tape.tmp
execute store result storage tape:tmp box.ny int 1 run scoreboard players get #i tape.tmp
scoreboard players operation #b tape.tmp *= #10000 tape.tmp
execute store result storage tape:tmp box.sy double 0.0001 run scoreboard players operation #b tape.tmp /= #i tape.tmp
scoreboard players operation #a tape.tmp = @s tape.z1
scoreboard players operation #a tape.tmp < @s tape.z2
scoreboard players operation #b tape.tmp = @s tape.z1
scoreboard players operation #b tape.tmp > @s tape.z2
execute store result storage tape:tmp box.z0 int 1 run scoreboard players get #a tape.tmp
execute store result storage tape:tmp box.z1 int 1 run scoreboard players add #b tape.tmp 1
scoreboard players operation #b tape.tmp -= #a tape.tmp
scoreboard players operation #i tape.tmp = #b tape.tmp
scoreboard players operation #i tape.tmp *= #4 tape.tmp
scoreboard players operation #i tape.tmp < #32 tape.tmp
execute store result storage tape:tmp box.nz int 1 run scoreboard players get #i tape.tmp
scoreboard players operation #b tape.tmp *= #10000 tape.tmp
execute store result storage tape:tmp box.sz double 0.0001 run scoreboard players operation #b tape.tmp /= #i tape.tmp
function tape:box with storage tape:tmp box
