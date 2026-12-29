# For testing: the next structure chest somebody opens for the first time is certainly cursed
scoreboard players set #next cursed.state 1
tellraw @s[scores={lang.de=0}] {text: "The next unopened structure chest is cursed.", color: "gray"}
tellraw @s[scores={lang.de=1}] {text: "Die nächste ungeöffnete Struktur-Truhe ist verflucht.", color: "gray"}
