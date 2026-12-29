$execute unless score $(name) orders.sum > #best orders.state run return 0
$scoreboard players operation #best orders.state = $(name) orders.sum
data modify storage orders:data best set from storage orders:data scan[0]
