# #size -> both borders and the area players may be in (1 block of tolerance; dx covers one block more)
execute store result storage border:tmp box.size int 1 run scoreboard players get #size border.tmp
scoreboard players operation #h border.tmp = #size border.tmp
execute store result storage border:tmp box.d int 1 run scoreboard players add #h border.tmp 1
scoreboard players operation #h border.tmp = #size border.tmp
scoreboard players operation #h border.tmp /= #2 border.tmp
scoreboard players add #h border.tmp 1
scoreboard players operation #t border.tmp = #x border.tmp
execute store result storage border:tmp box.x int 1 run scoreboard players operation #t border.tmp -= #h border.tmp
scoreboard players operation #t border.tmp = #z border.tmp
execute store result storage border:tmp box.z int 1 run scoreboard players operation #t border.tmp -= #h border.tmp
scoreboard players operation #t border.tmp = #nx border.tmp
execute store result storage border:tmp box.nx int 1 run scoreboard players operation #t border.tmp -= #h border.tmp
scoreboard players operation #t border.tmp = #nz border.tmp
execute store result storage border:tmp box.nz int 1 run scoreboard players operation #t border.tmp -= #h border.tmp
function border:resize_to with storage border:tmp box
execute if score #size border.tmp matches 500.. run advancement grant @a only server:border/500
