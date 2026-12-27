# The last runner keeps the relay's items and levels, the own ones come on top through the queue
data modify storage relay:tmp who set value {}
data modify storage relay:tmp who.owner set from storage relay:tmp k.owner
data modify storage relay:tmp q set from storage relay:tmp b.inv
data modify storage relay:tmp q append from storage relay:tmp b.eq.head
data modify storage relay:tmp q append from storage relay:tmp b.eq.chest
data modify storage relay:tmp q append from storage relay:tmp b.eq.legs
data modify storage relay:tmp q append from storage relay:tmp b.eq.feet
data modify storage relay:tmp q append from storage relay:tmp b.eq.offhand
data modify storage relay:tmp q append from storage relay:tmp b.x[]
function relay:queue
function relay:levels_add with storage relay:tmp b
