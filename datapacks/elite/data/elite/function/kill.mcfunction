# A player killed an elite; the loot with the token falls after this
advancement revoke @s only elite:kill
schedule function elite:victory 1t append
function server:elite/killed
