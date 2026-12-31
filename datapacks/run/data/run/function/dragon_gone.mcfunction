# As a helper cloud, once when no living dragon is left: `on origin` also finds a dead one (it stays for 10 s).
# An unloaded dragon is not found, so that is no win
data modify entity @s Owner set from storage run:data dragon
data remove storage run:data dragon
execute on origin if data entity @s {Health: 0.0f} run function run:win
kill @s
