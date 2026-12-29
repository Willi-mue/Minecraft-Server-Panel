# #lx #ly #lz = distance per axis. Rounded to one decimal: 10 * root(n) + 0.5 = (root(400 * n) + 1) / 2
scoreboard players set #n tape.tmp 0
scoreboard players operation #q tape.tmp = #lx tape.tmp
scoreboard players operation #q tape.tmp *= #q tape.tmp
scoreboard players operation #n tape.tmp += #q tape.tmp
scoreboard players operation #q tape.tmp = #ly tape.tmp
scoreboard players operation #q tape.tmp *= #q tape.tmp
scoreboard players operation #n tape.tmp += #q tape.tmp
scoreboard players operation #q tape.tmp = #lz tape.tmp
scoreboard players operation #q tape.tmp *= #q tape.tmp
scoreboard players operation #n tape.tmp += #q tape.tmp
scoreboard players operation #n tape.tmp *= #400 tape.tmp
scoreboard players set #r tape.tmp 40000
execute if score #n tape.tmp matches 0 run scoreboard players set #r tape.tmp 0
execute if score #n tape.tmp matches 1.. run function tape:root
scoreboard players add #r tape.tmp 1
scoreboard players operation #r tape.tmp /= #2 tape.tmp
scoreboard players operation #int tape.tmp = #r tape.tmp
scoreboard players operation #int tape.tmp /= #10 tape.tmp
scoreboard players operation #frac tape.tmp = #r tape.tmp
scoreboard players operation #frac tape.tmp %= #10 tape.tmp
# Both corner blocks count
scoreboard players add #lx tape.tmp 1
scoreboard players add #ly tape.tmp 1
scoreboard players add #lz tape.tmp 1
scoreboard players operation #count tape.tmp = #lx tape.tmp
scoreboard players operation #count tape.tmp *= #ly tape.tmp
scoreboard players operation #count tape.tmp *= #lz tape.tmp
scoreboard players operation #stacks tape.tmp = #count tape.tmp
scoreboard players operation #stacks tape.tmp /= #64 tape.tmp
scoreboard players operation #rest tape.tmp = #count tape.tmp
scoreboard players operation #rest tape.tmp %= #64 tape.tmp
# Flat = exactly one axis is 1 block thick (two: a line, the size says it all)
scoreboard players set #flat tape.tmp 0
execute if score #lx tape.tmp matches 1 run scoreboard players add #flat tape.tmp 1
execute if score #ly tape.tmp matches 1 run scoreboard players add #flat tape.tmp 1
execute if score #lz tape.tmp matches 1 run scoreboard players add #flat tape.tmp 1
title @s[scores={lang.de=0}] actionbar ["", {score: {name: "#lx", objective: "tape.tmp"}, color: "white"}, " × ", {score: {name: "#ly", objective: "tape.tmp"}, color: "white"}, " × ", {score: {name: "#lz", objective: "tape.tmp"}, color: "white"}]
tellraw @s[scores={lang.de=0}] ["", {text: "Tape measure: ", color: "yellow"}, {score: {name: "#lx", objective: "tape.tmp"}, color: "white"}, " × ", {score: {name: "#ly", objective: "tape.tmp"}, color: "white"}, " × ", {score: {name: "#lz", objective: "tape.tmp"}, color: "white"}, {text: " (width X × height Y × depth Z)", color: "gray"}]
tellraw @s[scores={lang.de=0}] ["", {text: "  Distance: ", color: "gray"}, {score: {name: "#int", objective: "tape.tmp"}, color: "white"}, ".", {score: {name: "#frac", objective: "tape.tmp"}, color: "white"}, {text: " (middle to middle of the blocks)", color: "gray"}]
execute if score #flat tape.tmp matches 1 run tellraw @s[scores={lang.de=0}] ["", {text: "  Area: ", color: "gray"}, {score: {name: "#count", objective: "tape.tmp"}, color: "white"}, {text: " block faces", color: "gray"}]
execute if score #count tape.tmp matches ..63 run tellraw @s[scores={lang.de=0}] ["", {text: "  Blocks: ", color: "gray"}, {score: {name: "#count", objective: "tape.tmp"}, color: "white"}]
execute if score #count tape.tmp matches 64.. run tellraw @s[scores={lang.de=0}] ["", {text: "  Blocks: ", color: "gray"}, {score: {name: "#count", objective: "tape.tmp"}, color: "white"}, {text: " (stacks of 64: ", color: "gray"}, {score: {name: "#stacks", objective: "tape.tmp"}, color: "gray"}, {text: " + ", color: "gray"}, {score: {name: "#rest", objective: "tape.tmp"}, color: "gray"}, {text: ")", color: "gray"}]
title @s[scores={lang.de=1}] actionbar ["", {score: {name: "#lx", objective: "tape.tmp"}, color: "white"}, " × ", {score: {name: "#ly", objective: "tape.tmp"}, color: "white"}, " × ", {score: {name: "#lz", objective: "tape.tmp"}, color: "white"}]
tellraw @s[scores={lang.de=1}] ["", {text: "Maßband: ", color: "yellow"}, {score: {name: "#lx", objective: "tape.tmp"}, color: "white"}, " × ", {score: {name: "#ly", objective: "tape.tmp"}, color: "white"}, " × ", {score: {name: "#lz", objective: "tape.tmp"}, color: "white"}, {text: " (Breite X × Höhe Y × Tiefe Z)", color: "gray"}]
tellraw @s[scores={lang.de=1}] ["", {text: "  Abstand: ", color: "gray"}, {score: {name: "#int", objective: "tape.tmp"}, color: "white"}, ",", {score: {name: "#frac", objective: "tape.tmp"}, color: "white"}, {text: " (Blockmitte zu Blockmitte)", color: "gray"}]
execute if score #flat tape.tmp matches 1 run tellraw @s[scores={lang.de=1}] ["", {text: "  Fläche: ", color: "gray"}, {score: {name: "#count", objective: "tape.tmp"}, color: "white"}, {text: " Blockflächen", color: "gray"}]
execute if score #count tape.tmp matches ..63 run tellraw @s[scores={lang.de=1}] ["", {text: "  Blöcke: ", color: "gray"}, {score: {name: "#count", objective: "tape.tmp"}, color: "white"}]
execute if score #count tape.tmp matches 64.. run tellraw @s[scores={lang.de=1}] ["", {text: "  Blöcke: ", color: "gray"}, {score: {name: "#count", objective: "tape.tmp"}, color: "white"}, {text: " (64er-Stapel: ", color: "gray"}, {score: {name: "#stacks", objective: "tape.tmp"}, color: "gray"}, {text: " + ", color: "gray"}, {score: {name: "#rest", objective: "tape.tmp"}, color: "gray"}, {text: ")", color: "gray"}]
