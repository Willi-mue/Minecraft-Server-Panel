# shortcut: all dimensions from data packs count as one, compare names if such packs are used
execute if dimension minecraft:overworld run return 0
execute if dimension minecraft:the_nether run return 1
execute if dimension minecraft:the_end run return 2
return 3
