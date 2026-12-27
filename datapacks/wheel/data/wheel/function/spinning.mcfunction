# Every tick of a spin: names flash by, slower and slower, then the wheel lands
execute if score #spin wheel.tmp matches 1 run function wheel:flash {pitch: 1.8}
execute if score #spin wheel.tmp matches 3 run function wheel:flash {pitch: 1.72}
execute if score #spin wheel.tmp matches 5 run function wheel:flash {pitch: 1.64}
execute if score #spin wheel.tmp matches 7 run function wheel:flash {pitch: 1.56}
execute if score #spin wheel.tmp matches 10 run function wheel:flash {pitch: 1.48}
execute if score #spin wheel.tmp matches 13 run function wheel:flash {pitch: 1.4}
execute if score #spin wheel.tmp matches 17 run function wheel:flash {pitch: 1.32}
execute if score #spin wheel.tmp matches 21 run function wheel:flash {pitch: 1.24}
execute if score #spin wheel.tmp matches 26 run function wheel:flash {pitch: 1.16}
execute if score #spin wheel.tmp matches 32 run function wheel:flash {pitch: 1.08}
execute if score #spin wheel.tmp matches 39 run function wheel:flash {pitch: 1.0}
execute if score #spin wheel.tmp matches 47 run function wheel:flash {pitch: 0.92}
execute if score #spin wheel.tmp matches 57 run function wheel:flash {pitch: 0.84}
scoreboard players add #spin wheel.tmp 1
execute unless score #spin wheel.tmp matches 71.. run return 0
function wheel:random
function wheel:land
