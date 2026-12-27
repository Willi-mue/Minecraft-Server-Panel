# G -> H, without what pays the debt
data modify storage onebag:t g set from storage onebag:t G[0]
data remove storage onebag:t G[0]
data modify storage onebag:t v set from storage onebag:t g.i
data modify storage onebag:t v.count set from storage onebag:t g.n
execute if function onebag:match store result storage onebag:t g.n int 1 run scoreboard players get #v onebag.t
execute unless data storage onebag:t g{n: 0} run data modify storage onebag:t H append from storage onebag:t g
execute if data storage onebag:t G[0] run function onebag:take_gain
