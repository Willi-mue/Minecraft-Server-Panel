# To whoever opened the barrel last, by name: a hopper may fill it while they are offline
$function orders:join {name: "$(name)"}
$scoreboard players operation $(name) orders.sum += #taken orders.state
$execute as $(name) run function orders:progress with storage orders:data goal
playsound minecraft:entity.villager.yes block @a ~ ~ ~ 0.5 1.2
