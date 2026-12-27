# As a player: the oldest go until there is room for a new one (#n, #min from handicap:count)
function handicap:drop_oldest
function handicap:count
execute if score #n hc.tmp >= #max hc.set run function handicap:make_room
