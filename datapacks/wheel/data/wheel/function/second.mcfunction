scoreboard players remove #rest wheel.tmp 1
execute if score #rest wheel.tmp matches ..0 run return run function wheel:end
scoreboard players operation #ten wheel.tmp = #rest wheel.tmp
scoreboard players operation #ten wheel.tmp %= #10 wheel.tmp
function wheel:second_of with storage wheel:tmp now
