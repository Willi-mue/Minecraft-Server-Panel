# Take what the order asks for, never more than is missing
$execute unless items block ~ ~ ~ container.* $(id) run return 0
scoreboard players set #taken orders.state 0
data modify storage orders:data items set from block ~ ~ ~ Items
# Only plain items: the block saves `components` only when something differs from the default
data remove storage orders:data items[{components: {}}]
data modify storage orders:data items[].goal set from storage orders:data goal.id
function orders:next
execute if score #taken orders.state matches ..0 run return 0
scoreboard players operation #sum orders.state += #taken orders.state
function orders:credit with entity @s data
execute if score #sum orders.state >= #goal orders.state run function orders:win
