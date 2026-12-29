scoreboard players set #on orders.state 2
data modify storage orders:data rest set from storage orders:data players
function orders:best
data modify storage orders:data scan set from storage orders:data players
function orders:pay_all
title @a[scores={lang.de=0}] title {text: "Order done!", color: "gold"}
title @a[scores={lang.de=1}] title {text: "Auftrag geschafft!", color: "gold"}
execute if score #best orders.state matches 1.. run function orders:win_text with storage orders:data best
execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1
