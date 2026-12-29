# 8 s after a win, a rocket per player every 10 ticks; they burst 14+ blocks up, out of damage range
scoreboard players remove #fw run.tmp 1
scoreboard players operation #r run.tmp = #fw run.tmp
scoreboard players operation #r run.tmp %= #40 run.tmp
execute if score #r run.tmp matches 0 at @a run summon minecraft:firework_rocket ~7 ~14 ~3 {LifeTime: 8, FireworksItem: {id: "minecraft:firework_rocket", count: 1, components: {"minecraft:fireworks": {explosions: [{shape: "large_ball", colors: [I; 11141375, 16733695], fade_colors: [I; 16777215], has_trail: true}]}}}}
execute if score #r run.tmp matches 10 at @a run summon minecraft:firework_rocket ~-6 ~15 ~5 {LifeTime: 10, FireworksItem: {id: "minecraft:firework_rocket", count: 1, components: {"minecraft:fireworks": {explosions: [{shape: "star", colors: [I; 16766720], fade_colors: [I; 16733525], has_twinkle: true}]}}}}
execute if score #r run.tmp matches 20 at @a run summon minecraft:firework_rocket ~3 ~14 ~-7 {LifeTime: 9, FireworksItem: {id: "minecraft:firework_rocket", count: 1, components: {"minecraft:fireworks": {explosions: [{shape: "burst", colors: [I; 5636095, 5592575], has_trail: true, has_twinkle: true}]}}}}
execute if score #r run.tmp matches 30 at @a run summon minecraft:firework_rocket ~-5 ~15 ~-5 {LifeTime: 10, FireworksItem: {id: "minecraft:firework_rocket", count: 1, components: {"minecraft:fireworks": {explosions: [{shape: "large_ball", colors: [I; 5635925], fade_colors: [I; 16777045], has_twinkle: true}]}}}}
