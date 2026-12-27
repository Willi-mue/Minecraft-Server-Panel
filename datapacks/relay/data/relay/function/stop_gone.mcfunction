scoreboard players add #turn relay.tmp 1
data modify storage relay:tmp who set value {}
data modify storage relay:tmp who.owner set from storage relay:bag body.owner
data modify storage relay:tmp q set from storage relay:bag body.inv
data modify storage relay:tmp q append from storage relay:bag body.eq.head
data modify storage relay:tmp q append from storage relay:bag body.eq.chest
data modify storage relay:tmp q append from storage relay:bag body.eq.legs
data modify storage relay:tmp q append from storage relay:bag body.eq.feet
data modify storage relay:tmp q append from storage relay:bag body.eq.offhand
function relay:queue
