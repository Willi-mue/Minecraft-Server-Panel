# By name: they may be offline. In a tie everybody with the most items gets the extra
$scoreboard players add $(name) orders.due 1
$execute if score #best orders.state matches 1.. if score $(name) orders.sum = #best orders.state run scoreboard players add $(name) orders.top 1
