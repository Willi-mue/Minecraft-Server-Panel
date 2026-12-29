$execute if score $(name) orders.in matches 1 run return 0
$scoreboard players set $(name) orders.in 1
$data modify storage orders:data players append value {name: "$(name)"}
