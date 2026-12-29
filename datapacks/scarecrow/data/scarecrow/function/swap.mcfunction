# The marker remembers the moisture; it is saved with the chunk, so a stop in between loses nothing
execute if block ~ ~ ~ minecraft:farmland[moisture=0] run summon minecraft:marker ~0.5 ~ ~0.5 {Tags: ["scarecrow.soil"], data: {moisture: 0}}
execute if block ~ ~ ~ minecraft:farmland[moisture=1] run summon minecraft:marker ~0.5 ~ ~0.5 {Tags: ["scarecrow.soil"], data: {moisture: 1}}
execute if block ~ ~ ~ minecraft:farmland[moisture=2] run summon minecraft:marker ~0.5 ~ ~0.5 {Tags: ["scarecrow.soil"], data: {moisture: 2}}
execute if block ~ ~ ~ minecraft:farmland[moisture=3] run summon minecraft:marker ~0.5 ~ ~0.5 {Tags: ["scarecrow.soil"], data: {moisture: 3}}
execute if block ~ ~ ~ minecraft:farmland[moisture=4] run summon minecraft:marker ~0.5 ~ ~0.5 {Tags: ["scarecrow.soil"], data: {moisture: 4}}
execute if block ~ ~ ~ minecraft:farmland[moisture=5] run summon minecraft:marker ~0.5 ~ ~0.5 {Tags: ["scarecrow.soil"], data: {moisture: 5}}
execute if block ~ ~ ~ minecraft:farmland[moisture=6] run summon minecraft:marker ~0.5 ~ ~0.5 {Tags: ["scarecrow.soil"], data: {moisture: 6}}
execute if block ~ ~ ~ minecraft:farmland[moisture=7] run summon minecraft:marker ~0.5 ~ ~0.5 {Tags: ["scarecrow.soil"], data: {moisture: 7}}
setblock ~ ~ ~ minecraft:dirt_path strict
