# Villagers keep the offers they have (plain vanilla items); nothing new is added
schedule clear villager:near
scoreboard objectives remove villager.tmp
data remove storage villager:pool farmer
data remove storage villager:pool fisherman
data remove storage villager:pool shepherd
data remove storage villager:pool fletcher
data remove storage villager:pool librarian
data remove storage villager:pool cartographer
data remove storage villager:pool cleric
data remove storage villager:pool butcher
data remove storage villager:pool leatherworker
data remove storage villager:pool mason
data remove storage villager:pool armorer
data remove storage villager:pool toolsmith
data remove storage villager:pool weaponsmith
data remove storage villager:tmp list
data remove storage villager:tmp id
data remove storage villager:tmp level
data remove storage villager:tmp max
data remove storage villager:tmp i
tellraw @s "Dorfbewohner-Handel: entfernt, vorhandene Angebote bleiben. Du kannst das Pack jetzt ausschalten."
