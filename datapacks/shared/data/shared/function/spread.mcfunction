# Everybody takes what the others lost this tick
scoreboard players set #sum shared.tmp 0
scoreboard players operation #sum shared.tmp += @a shared.dmg
execute as @a run scoreboard players operation @s shared.tmp = #sum shared.tmp
execute as @a run scoreboard players operation @s shared.tmp -= @s shared.dmg
execute as @a[scores={shared.tmp=1..}] run function shared:hurt_me
