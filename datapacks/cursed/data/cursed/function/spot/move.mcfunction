# To the next block if two blocks are free there, else one step up; then down to the floor
execute if score #wet cursed.state matches 1 if block ~ ~ ~ #cursed:swim if block ~ ~1 ~ #cursed:swim run return run function cursed:spot/land
execute if block ~ ~ ~ #cursed:free if block ~ ~1 ~ #cursed:free run return run function cursed:spot/land
execute unless block ~ ~ ~ #cursed:bad_floor if block ~ ~1 ~ #cursed:free if block ~ ~2 ~ #cursed:free run return run function cursed:spot/up
