# Language of the chat messages: lang.de 0 = English, 1 = German (default); lang.left = left the
# server since the last hello; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add lang.left minecraft.custom:minecraft.leave_game
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# #phase run.state belongs to the pack "run"; without that pack it is not set and the challenge never starts
scoreboard objectives add run.state dummy
# in 1 = holds a copy of the bag; left 1.. = that copy is out of date (was offline or dead), never compare it
scoreboard objectives add onebag.in dummy
scoreboard objectives add onebag.left minecraft.custom:minecraft.leave_game
scoreboard objectives add onebag.up dummy
scoreboard objectives add onebag.id dummy
# Scratch; #on 1 = the bag exists (storage onebag:bag: s = item per slot, raw = the same like player NBT)
scoreboard objectives add onebag.t dummy
scoreboard players add #on onebag.t 0
# After a crash the saved players may not fit the saved bag: everybody who is not online gets a new copy
tag @a[scores={onebag.left=0}] add onebag.current
scoreboard players add * onebag.left 1
scoreboard players set @a[tag=onebag.current] onebag.left 0
tag @a remove onebag.current
