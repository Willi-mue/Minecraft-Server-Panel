# A click on a furnace or chest opens its window before the wrench hears of it. So while a player with
# the wrench aims at such a block, an invisible interaction entity covers it and takes the click. It
# stays as long as somebody aims at it (a new entity every tick would swallow the click).
tag @e[type=minecraft:interaction, tag=wrench.target] remove wrench.keep
execute as @a[gamemode=!spectator, gamemode=!adventure] if items entity @s weapon.mainhand minecraft:trial_key[minecraft:custom_data~{wrench: 1b}] run function wrench:look {aim: 1}
kill @e[type=minecraft:interaction, tag=wrench.target, tag=!wrench.keep]
