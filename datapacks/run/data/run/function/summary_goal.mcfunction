# A line with the time of a goal that was reached
$execute unless data storage run:data splits.$(id) run return 0
$tellraw @a[scores={lang.de=0}] [{text: "  $(en): ", color: "gray"}, {nbt: "splits.$(id)", storage: "run:data", interpret: true, color: "white"}]
$tellraw @a[scores={lang.de=1}] [{text: "  $(de): ", color: "gray"}, {nbt: "splits.$(id)", storage: "run:data", interpret: true, color: "white"}]
