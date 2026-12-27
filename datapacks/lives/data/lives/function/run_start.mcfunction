# Full lives, all tasks open (also from #run:start)
scoreboard players operation #lives lives.tmp = #start lives.set
scoreboard players set #used lives.tmp 0
scoreboard players set #end lives.tmp 0
scoreboard players reset * lives.died
function lives:open_tasks
function lives:gains
function lives:bar
