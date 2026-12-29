# Once a second during a blood moon: natural hostile mobs drop double loot, extra mobs every 2 s
execute as @e[type=minecraft:zombie,tag=!events.seen] run function events:blood/mark {t: "events:bm/zombie"}
execute as @e[type=minecraft:husk,tag=!events.seen] run function events:blood/mark {t: "events:bm/husk"}
execute as @e[type=minecraft:drowned,tag=!events.seen] run function events:blood/mark {t: "events:bm/drowned"}
execute as @e[type=minecraft:skeleton,tag=!events.seen] run function events:blood/mark {t: "events:bm/skeleton"}
execute as @e[type=minecraft:stray,tag=!events.seen] run function events:blood/mark {t: "events:bm/stray"}
execute as @e[type=minecraft:spider,tag=!events.seen] run function events:blood/mark {t: "events:bm/spider"}
execute as @e[type=minecraft:cave_spider,tag=!events.seen] run function events:blood/mark {t: "events:bm/cave_spider"}
execute as @e[type=minecraft:creeper,tag=!events.seen] run function events:blood/mark {t: "events:bm/creeper"}
scoreboard players remove #mob events.state 1
execute if score #mob events.state matches ..0 run function events:mobs/spawn_round
