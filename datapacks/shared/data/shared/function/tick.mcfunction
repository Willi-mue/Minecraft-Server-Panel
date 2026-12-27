execute unless entity @a[scores={shared.dmg=1..}] run return 0
execute store result score #active shared.tmp run function shared:active
execute if score #active shared.tmp matches 1 run function shared:spread
# Also forgets the damage that was just passed on
scoreboard players set @a shared.dmg 0
