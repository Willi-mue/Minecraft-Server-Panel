# As the player, every tick while the wrench is "used" (its consumable never finishes): one click = one
# turn, so only the first tick of a click counts
advancement revoke @s only wrench:use
function wrench:once {gap: 1}
