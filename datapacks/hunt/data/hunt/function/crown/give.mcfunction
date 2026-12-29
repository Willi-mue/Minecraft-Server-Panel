scoreboard players reset @s hunt.due
execute if score @s lang.de matches 0 run data modify storage hunt:data text set value {name: "Travelling Crown", round: "Mob hunt, round"}
execute unless score @s lang.de matches 0 run data modify storage hunt:data text set value {name: "Wanderkrone", round: "Mob-Jagd, Runde"}
data modify storage hunt:data text.crown set from storage hunt:data crown
data modify storage hunt:data text.won set from storage hunt:data won
function hunt:crown/item with storage hunt:data text
