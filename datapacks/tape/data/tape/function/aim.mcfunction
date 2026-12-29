# A block that reacts to a click (chest, door, ...) is covered with an invisible interaction entity
# while a player aims at it with the tape: the click then hits that and nothing opens
execute if entity @s[gamemode=spectator] run return run tag @s remove tape.hold
execute unless items entity @s weapon.mainhand minecraft:trial_key[minecraft:custom_data~{tape: 1b}] run return run tag @s remove tape.hold
function tape:look {then: "cover", step: 0.1, per_block: 10}
