# Succeeds when three blocks are free: for mobs taller than two blocks
execute if block ~ ~2 ~ #cursed:free run return 1
return fail
