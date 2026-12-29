$execute store result score #n orders.state if items block ~ ~ ~ container.$(Slot) $(goal)
scoreboard players operation #left orders.state = #goal orders.state
scoreboard players operation #left orders.state -= #sum orders.state
scoreboard players operation #left orders.state -= #taken orders.state
scoreboard players operation #n orders.state < #left orders.state
execute if score #n orders.state matches ..0 run return 0
scoreboard players operation #taken orders.state += #n orders.state
scoreboard players set #minus orders.state 0
scoreboard players operation #minus orders.state -= #n orders.state
$item modify block ~ ~ ~ container.$(Slot) orders:take
