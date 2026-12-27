# Two players took the same items in the same tick: each loss D[0] beyond the first is a duplicate somewhere.
# Take #r items away again: from the gains, the bag, cursors and crafting grids, just dropped items
data modify storage onebag:t d set from storage onebag:t D[0]
data remove storage onebag:t D[0]
execute store result score #r onebag.t run data get storage onebag:t d.n
data modify storage onebag:t H set value []
execute if data storage onebag:t G[0] run function onebag:take_gain
data modify storage onebag:t G set from storage onebag:t H
execute if score #r onebag.t matches 1.. run function onebag:take_same with storage onebag:t d
execute if score #r onebag.t matches 1.. run function onebag:take_all
execute if score #r onebag.t matches 1.. as @a[scores={onebag.in=1, onebag.up=1}] run function onebag:take_hands
execute if score #r onebag.t matches 1.. run function onebag:take_dropped with storage onebag:t d.i
# Not found (used up, or already in a chest). If it was one changed item, its new version does not count either
# shortcut: a copy that went into a chest or was placed in the same tick stays, needs a debt list if it ever matters
execute if score #r onebag.t matches 1.. run function onebag:forget with storage onebag:t d
execute if data storage onebag:t D[0] run function onebag:settle
