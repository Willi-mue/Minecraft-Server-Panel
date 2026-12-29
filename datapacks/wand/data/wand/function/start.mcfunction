# In the middle of the clicked block. n = step to the new row, a b c d = steps along the clicked face
$execute if block ~ ~ ~ #minecraft:slabs[type=$(slab)] run return 0
execute if block ~ ~ ~ #minecraft:slabs[type=double] run return run function wand:say {en: "The wand cannot build with this block", de: "Mit diesem Block baut der Stab nicht"}
# match = states a connected block must share, dry / wet = states of the new block outside / in water
data modify storage wand:tmp row set value {id: "minecraft:air", match: "", dry: "", wet: "waterlogged=true"}
$data modify storage wand:tmp row merge value {n: "$(n)", a: "$(a)", b: "$(b)", c: "$(c)", d: "$(d)"}
execute if block ~ ~ ~ #minecraft:leaves run data modify storage wand:tmp row merge value {dry: "persistent=true", wet: "persistent=true,waterlogged=true"}
function wand:state {tag: "minecraft:slabs", state: "type=bottom"}
function wand:state {tag: "minecraft:slabs", state: "type=top"}
function wand:state {tag: "wand:axis", state: "axis=x"}
function wand:state {tag: "wand:axis", state: "axis=y"}
function wand:state {tag: "wand:axis", state: "axis=z"}
function wand:state {tag: "wand:facing", state: "facing=north"}
function wand:state {tag: "wand:facing", state: "facing=east"}
function wand:state {tag: "wand:facing", state: "facing=south"}
function wand:state {tag: "wand:facing", state: "facing=west"}
function wand:state {tag: "minecraft:stairs", state: "facing=north,half=bottom"}
function wand:state {tag: "minecraft:stairs", state: "facing=east,half=bottom"}
function wand:state {tag: "minecraft:stairs", state: "facing=south,half=bottom"}
function wand:state {tag: "minecraft:stairs", state: "facing=west,half=bottom"}
function wand:state {tag: "minecraft:stairs", state: "facing=north,half=top"}
function wand:state {tag: "minecraft:stairs", state: "facing=east,half=top"}
function wand:state {tag: "minecraft:stairs", state: "facing=south,half=top"}
function wand:state {tag: "minecraft:stairs", state: "facing=west,half=top"}
execute summon minecraft:item_display run function wand:id
function wand:build with storage wand:tmp row
