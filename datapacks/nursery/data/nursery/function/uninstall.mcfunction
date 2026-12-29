# Before switching the pack off. The blocks stay as plain-looking jukeboxes; one broken while the pack is off
# drops a plain jukebox.
schedule clear nursery:clean
schedule clear nursery:plant
kill @e[type=minecraft:block_display, tag=nursery.part]
scoreboard objectives remove nursery.tmp
data remove storage nursery:tmp at
execute if score @s lang.de matches 0 run return run tellraw @s "Tree nursery: stopped. Break the nursery blocks (they look like jukeboxes now) before you switch the pack off, then you get them back as nurseries."
tellraw @s "Baumschule: angehalten. Baue die Baumschulen (sehen jetzt wie Plattenspieler aus) ab, bevor du das Pack ausschaltest, dann bekommst du sie als Baumschule zurück."
