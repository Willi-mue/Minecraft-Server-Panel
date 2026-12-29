# As a marker in a block of the face: builds in front of it, then goes on to its neighbours
execute if score #left wand.tmp matches ..0 run return 0
$execute positioned $(n) unless function wand:free run return 0
scoreboard players set #water wand.tmp 0
$execute if block ~ ~ ~ #wand:waterloggable positioned $(n) if predicate wand:water run scoreboard players set #water wand.tmp 1
scoreboard players set #ok wand.tmp 0
$execute if score #water wand.tmp matches 0 positioned $(n) store result score #ok wand.tmp run function wand:set {id: "$(id)", state: "$(dry)"}
$execute if score #water wand.tmp matches 1 positioned $(n) store result score #ok wand.tmp run function wand:set {id: "$(id)", state: "$(wet)"}
# Outside the build height or not loaded: nothing built, nothing to pay
execute unless score #ok wand.tmp matches 1 run return 0
scoreboard players remove #left wand.tmp 1
$execute positioned $(a) if block ~ ~ ~ $(id)[$(match)] unless entity @e[type=minecraft:marker, tag=wand.cell, distance=..0.1] run summon minecraft:marker ~ ~ ~ {Tags: ["wand.cell", "wand.next"]}
$execute positioned $(b) if block ~ ~ ~ $(id)[$(match)] unless entity @e[type=minecraft:marker, tag=wand.cell, distance=..0.1] run summon minecraft:marker ~ ~ ~ {Tags: ["wand.cell", "wand.next"]}
$execute positioned $(c) if block ~ ~ ~ $(id)[$(match)] unless entity @e[type=minecraft:marker, tag=wand.cell, distance=..0.1] run summon minecraft:marker ~ ~ ~ {Tags: ["wand.cell", "wand.next"]}
$execute positioned $(d) if block ~ ~ ~ $(id)[$(match)] unless entity @e[type=minecraft:marker, tag=wand.cell, distance=..0.1] run summon minecraft:marker ~ ~ ~ {Tags: ["wand.cell", "wand.next"]}
