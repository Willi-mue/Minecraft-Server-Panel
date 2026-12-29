# As a chest minecart: `loot insert` only knows blocks, so 4 single items go into its first empty slots
scoreboard players set #ok cursed.state 1
scoreboard players set #put cursed.state 4
scoreboard players set #hit cursed.state 0
data merge storage cursed:cart {slot: 0}
function cursed:cart/slot with storage cursed:cart
