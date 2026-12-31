# As and at a player: a rocket somewhere above, only under the open sky: it bursts 14+ blocks up, out of damage range
execute unless predicate wheel:sky run return run particle minecraft:firework ~ ~1 ~ 1.5 0.8 1.5 0.08 20
execute store result storage wheel:tmp s.x int 1 run random value -9..9
execute store result storage wheel:tmp s.z int 1 run random value -9..9
execute store result storage wheel:tmp s.n int 1 run random value 1..5
function wheel:firework_at with storage wheel:tmp s
