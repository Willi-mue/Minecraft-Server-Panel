scoreboard players set #tick border.tmp 0
function border:bar
execute if score #st border.tmp matches 2 if score #island border.tmp matches 1 run function border:island with storage border:tmp pos
execute unless function border:active run return 0
execute as @a unless score @s border.seen = #run border.tmp run function border:baseline
function border:check
