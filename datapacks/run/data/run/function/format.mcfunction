# #ticks -> run:data time "h:mm:ss"
scoreboard players operation #f run.tmp = #ticks run.state
function run:format_to {to: "time"}
