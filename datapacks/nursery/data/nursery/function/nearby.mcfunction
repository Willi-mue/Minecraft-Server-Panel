execute store result storage nursery:tmp at.x int 1 run random value -6..6
execute store result storage nursery:tmp at.z int 1 run random value -6..6
return run function nursery:offset with storage nursery:tmp at
