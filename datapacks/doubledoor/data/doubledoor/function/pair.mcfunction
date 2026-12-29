# At the lower half of the clicked leaf; the partner stands at x, z. Wood needs the same wood; copper
# goes with any copper, because two leaves rarely age at the same time.
$execute if block ~ ~ ~ minecraft:oak_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "oak_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute if block ~ ~ ~ minecraft:spruce_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "spruce_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute if block ~ ~ ~ minecraft:birch_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "birch_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute if block ~ ~ ~ minecraft:jungle_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "jungle_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute if block ~ ~ ~ minecraft:acacia_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "acacia_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute if block ~ ~ ~ minecraft:dark_oak_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "dark_oak_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute if block ~ ~ ~ minecraft:pale_oak_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "pale_oak_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute if block ~ ~ ~ minecraft:crimson_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "crimson_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute if block ~ ~ ~ minecraft:warped_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "warped_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute if block ~ ~ ~ minecraft:mangrove_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "mangrove_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute if block ~ ~ ~ minecraft:bamboo_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "bamboo_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute if block ~ ~ ~ minecraft:cherry_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "cherry_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute if block ~ ~ ~ minecraft:poplar_door positioned ~$(x) ~ ~$(z) run return run function doubledoor:move {door: "poplar_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
execute unless block ~ ~ ~ #doubledoor:copper run return 0
$execute positioned ~$(x) ~ ~$(z) if block ~ ~ ~ minecraft:copper_door run return run function doubledoor:move {door: "copper_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute positioned ~$(x) ~ ~$(z) if block ~ ~ ~ minecraft:exposed_copper_door run return run function doubledoor:move {door: "exposed_copper_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute positioned ~$(x) ~ ~$(z) if block ~ ~ ~ minecraft:weathered_copper_door run return run function doubledoor:move {door: "weathered_copper_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute positioned ~$(x) ~ ~$(z) if block ~ ~ ~ minecraft:oxidized_copper_door run return run function doubledoor:move {door: "oxidized_copper_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute positioned ~$(x) ~ ~$(z) if block ~ ~ ~ minecraft:waxed_copper_door run return run function doubledoor:move {door: "waxed_copper_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute positioned ~$(x) ~ ~$(z) if block ~ ~ ~ minecraft:waxed_exposed_copper_door run return run function doubledoor:move {door: "waxed_exposed_copper_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute positioned ~$(x) ~ ~$(z) if block ~ ~ ~ minecraft:waxed_weathered_copper_door run return run function doubledoor:move {door: "waxed_weathered_copper_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
$execute positioned ~$(x) ~ ~$(z) if block ~ ~ ~ minecraft:waxed_oxidized_copper_door run return run function doubledoor:move {door: "waxed_oxidized_copper_door", open: "$(open)", other: "$(other)", facing: "$(facing)", hinge: "$(hinge)"}
return 0
