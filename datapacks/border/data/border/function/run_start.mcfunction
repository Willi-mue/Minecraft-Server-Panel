# From #run:start. Commands cannot read the centre of a border, so one the world already has could not be put
# back afterwards: then the challenge stays off
function border:restore
scoreboard players set #size border.tmp 0
execute store result score #w border.tmp in minecraft:overworld run worldborder get
execute store result score #w2 border.tmp in minecraft:the_nether run worldborder get
execute unless score #w border.tmp matches 59999968 run return run function border:refuse
execute unless score #w2 border.tmp matches 59999968 run return run function border:refuse
scoreboard players set #size border.tmp 16
scoreboard players set #n border.tmp 0
scoreboard players set #st border.tmp 1
scoreboard players set #attempt border.tmp 0
scoreboard players set #best border.tmp -1
tellraw @a[scores={lang.de=0}] [{text: "⬜ ", color: "aqua"}, {text: "Looking for a start with trees at a stronghold. You will be taken there, the time starts then.", color: "gray"}]
tellraw @a[scores={lang.de=1}] [{text: "⬜ ", color: "aqua"}, {text: "Suche einen Startplatz mit Bäumen an einer Festung. Ihr werdet hingebracht, erst dann läuft die Zeit.", color: "gray"}]
function border:bar
function border:search/next
