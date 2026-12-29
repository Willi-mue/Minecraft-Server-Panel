# As the item: where the line of sight enters and leaves its block (1 block = 625). The side entered last is
# the clicked one. A miss of up to half a block is fine, the player may have turned since.
execute store result score #cx hammer.tmp run data get entity @s Pos[0] 64
execute store result score #cy hammer.tmp run data get entity @s Pos[1] 64
execute store result score #cz hammer.tmp run data get entity @s Pos[2] 64
scoreboard players set #in hammer.tmp -1000000
scoreboard players set #out hammer.tmp 1000000
function hammer:axis {a: "x", n: 1}
function hammer:axis {a: "y", n: 2}
function hammer:axis {a: "z", n: 3}
scoreboard players operation #in hammer.tmp -= #out hammer.tmp
execute if score #in hammer.tmp matches ..0 run scoreboard players set #in hammer.tmp 0
execute if score #in hammer.tmp >= #best hammer.tmp run return 0
scoreboard players operation #best hammer.tmp = #in hammer.tmp
scoreboard players operation #side hammer.tmp = #axis hammer.tmp
tag @e[type=minecraft:item, tag=hammer.at] remove hammer.at
tag @s add hammer.at
