# Line of sight: fine steps for a click, coarse ones for the cover, which is looked up every tick
$execute if function tape:solid run return run function tape:$(then)
scoreboard players remove #steps tape.tmp 1
$execute if score #steps tape.tmp matches 0.. positioned ^ ^ ^$(step) run return run function tape:ray {then: "$(then)", step: $(step)}
return 0
