# The challenge is over: one living member keeps the items, all other copies go. Nobody there: the bag waits
execute as @a[scores={onebag.in=1, onebag.left=0}, limit=1] run function onebag:keep
