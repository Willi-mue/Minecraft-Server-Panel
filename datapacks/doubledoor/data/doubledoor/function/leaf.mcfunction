# At a leaf with the new state (either half): 1 = its partner was moved too
$execute if block ~ ~ ~ #doubledoor:doors[half=upper] positioned ~ ~-1 ~ run return run function doubledoor:leaf {open: "$(open)", other: "$(other)"}
$execute if block ~ ~ ~ #doubledoor:doors[half=lower,facing=north,hinge=left] run return run function doubledoor:pair {open: "$(open)", other: "$(other)", facing: "north", hinge: "right", x: 1, z: 0}
$execute if block ~ ~ ~ #doubledoor:doors[half=lower,facing=north,hinge=right] run return run function doubledoor:pair {open: "$(open)", other: "$(other)", facing: "north", hinge: "left", x: -1, z: 0}
$execute if block ~ ~ ~ #doubledoor:doors[half=lower,facing=south,hinge=left] run return run function doubledoor:pair {open: "$(open)", other: "$(other)", facing: "south", hinge: "right", x: -1, z: 0}
$execute if block ~ ~ ~ #doubledoor:doors[half=lower,facing=south,hinge=right] run return run function doubledoor:pair {open: "$(open)", other: "$(other)", facing: "south", hinge: "left", x: 1, z: 0}
$execute if block ~ ~ ~ #doubledoor:doors[half=lower,facing=east,hinge=left] run return run function doubledoor:pair {open: "$(open)", other: "$(other)", facing: "east", hinge: "right", x: 0, z: 1}
$execute if block ~ ~ ~ #doubledoor:doors[half=lower,facing=east,hinge=right] run return run function doubledoor:pair {open: "$(open)", other: "$(other)", facing: "east", hinge: "left", x: 0, z: -1}
$execute if block ~ ~ ~ #doubledoor:doors[half=lower,facing=west,hinge=left] run return run function doubledoor:pair {open: "$(open)", other: "$(other)", facing: "west", hinge: "right", x: 0, z: -1}
$execute if block ~ ~ ~ #doubledoor:doors[half=lower,facing=west,hinge=right] run return run function doubledoor:pair {open: "$(open)", other: "$(other)", facing: "west", hinge: "left", x: 0, z: 1}
return 0
