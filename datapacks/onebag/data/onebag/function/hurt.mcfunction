# As a player who was hurt. A deadly hit: empty the bag right now, before the same explosion kills the
# next player, who would drop everything a second time
advancement revoke @s only onebag:hurt
execute unless score #on onebag.t matches 1 run return 0
execute unless score @s onebag.in matches 1 run return 0
execute if data entity @s {Health: 0.0f} run function onebag:sync
