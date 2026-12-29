# Language of the chat messages: lang.de 0 = English, 1 = German (default); lang.left = left the
# server since the last hello; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add lang.left minecraft.custom:minecraft.leave_game
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# Per player: state (1 = corner 1 set, 2 = measured), both corners, dimension (see dim), ticks the
# outline still shows, game time of the last click / scratch values (names starting with #)
scoreboard objectives add tape.state dummy
scoreboard objectives add tape.x1 dummy
scoreboard objectives add tape.y1 dummy
scoreboard objectives add tape.z1 dummy
scoreboard objectives add tape.x2 dummy
scoreboard objectives add tape.y2 dummy
scoreboard objectives add tape.z2 dummy
scoreboard objectives add tape.dim dummy
scoreboard objectives add tape.show dummy
scoreboard objectives add tape.last dummy
scoreboard objectives add tape.tmp dummy
scoreboard players set #2 tape.tmp 2
scoreboard players set #4 tape.tmp 4
scoreboard players set #10 tape.tmp 10
scoreboard players set #32 tape.tmp 32
scoreboard players set #64 tape.tmp 64
scoreboard players set #400 tape.tmp 400
scoreboard players set #10000 tape.tmp 10000
function tape:second
