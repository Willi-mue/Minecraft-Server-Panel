# As the player who clicked the target on a block with a window. A held button clicks every 4 ticks
advancement revoke @s only wrench:click
execute unless items entity @s weapon.mainhand minecraft:trial_key[minecraft:custom_data~{wrench: 1b}] run return 0
function wrench:once {gap: 5}
