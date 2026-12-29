execute if block ~ ~ ~ #minecraft:stairs[facing=north] run function wrench:keep {state: "facing=north"}
execute if block ~ ~ ~ #minecraft:stairs[facing=east] run function wrench:keep {state: "facing=east"}
execute if block ~ ~ ~ #minecraft:stairs[facing=south] run function wrench:keep {state: "facing=south"}
execute if block ~ ~ ~ #minecraft:stairs[facing=west] run function wrench:keep {state: "facing=west"}
execute if block ~ ~ ~ #minecraft:stairs[half=bottom] run return run function wrench:set {to: "half=top"}
function wrench:set {to: "half=bottom"}
