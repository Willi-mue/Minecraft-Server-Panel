# As a grown animal that could breed. Named or leashed ones belong to somebody: leave them alone.
execute if data entity @s CustomName run return 0
execute if data entity @s leash run return 0
execute if score @s trough.next > #now trough.tmp run return 0
tag @s add trough.ready
