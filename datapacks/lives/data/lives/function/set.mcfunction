# From the menu, e.g. {key:"start",value:5}
$scoreboard players set #$(key) lives.set $(value)
function lives:gains
execute if score #used lives.tmp matches 0 run function lives:run_start
function lives:bar
function lives:menu
