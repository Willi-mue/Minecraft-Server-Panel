# By name: the winner may be offline
$scoreboard players add $(leader) hunt.wins 1
$function server:hunt/won {leader: "$(leader)"}
scoreboard players reset * hunt.crown
scoreboard players reset * hunt.due
$execute store result storage hunt:data crown int 1 run scoreboard players operation $(leader) hunt.crown = #round hunt.wins
$scoreboard players set $(leader) hunt.due 1
# For the text on the crown
data modify storage hunt:data won set from storage hunt:data mob
$tellraw @a[scores={lang.de=0}] [{text: "♛ ", color: "gold"}, {text: "$(leader)", color: "gold", bold: true}, {text: " wins the mob hunt with ", color: "yellow"}, {score: {name: "#top", objective: "hunt.state"}, color: "white"}, {text: " points and gets the travelling crown!", color: "yellow"}]
$tellraw @a[scores={lang.de=1}] [{text: "♛ ", color: "gold"}, {text: "$(leader)", color: "gold", bold: true}, {text: " gewinnt die Mob-Jagd mit ", color: "yellow"}, {score: {name: "#top", objective: "hunt.state"}, color: "white"}, {text: " Punkten und bekommt die Wanderkrone!", color: "yellow"}]
execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1
