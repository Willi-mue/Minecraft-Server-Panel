# As a villager: every level it has needs one offer of ours. They carry the price multiplier 0.0501 (vanilla: 0.05 / 0.2)
# as a mark, so the count stays right after a zombie infection and cure, and starts again with a new profession.
# No offers yet: vanilla draws its own at the first click, and only if there are none.
execute unless data entity @s Offers.Recipes[0] run return 0
execute unless entity @s[tag=villager.prices2] run function villager:reprice
execute store result score #level villager.tmp run data get entity @s VillagerData.level
execute store result score #have villager.tmp if data entity @s Offers.Recipes[{priceMultiplier: 0.0501f}]
execute if score #have villager.tmp >= #level villager.tmp run return 0
scoreboard players add #have villager.tmp 1
data modify storage villager:tmp id set string entity @s VillagerData.profession 10
execute store result storage villager:tmp level int 1 run scoreboard players get #have villager.tmp
data remove storage villager:tmp list
function villager:pool with storage villager:tmp
# A profession of another data pack
execute unless data storage villager:tmp list[0] run return 0
# Rounded down: one less than the number of offers
execute store result storage villager:tmp max int 0.99999 run data get storage villager:tmp list
function villager:roll with storage villager:tmp
function villager:add with storage villager:tmp
function villager:check
