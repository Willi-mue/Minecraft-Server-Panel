# At the chest, as the player: two markers (chest, place of the player); the wave comes a second later
scoreboard players set #next cursed.state 0
summon minecraft:marker ~ ~ ~ {Tags: ["cursed.chest"]}
$execute at @s align xyz run summon minecraft:marker ~0.5 ~ ~0.5 {Tags: ["cursed.start"], data: {place: "$(place)"}}
function server:cursed/opened
playsound minecraft:entity.elder_guardian.curse hostile @a[distance=..16] ~ ~ ~ 0.6 1.2
particle minecraft:soul ~ ~0.4 ~ 0.4 0.3 0.4 0.03 30
tellraw @a[distance=..16,scores={lang.de=0}] [{text: "☠ ", color: "dark_red"}, {text: "This chest is cursed!", color: "red"}]
tellraw @a[distance=..16,scores={lang.de=1}] [{text: "☠ ", color: "dark_red"}, {text: "Diese Truhe ist verflucht!", color: "red"}]
schedule function cursed:due 20t append
