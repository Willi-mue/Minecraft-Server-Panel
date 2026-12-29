# Language of the chat messages: lang.de 0 = English, 1 = German (default); lang.left = left the
# server since the last hello; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add lang.left minecraft.custom:minecraft.leave_game
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# Deaths since the last check / number shared by all entities of one grave / scratch
scoreboard objectives add graves.d deathCount
scoreboard objectives add graves.id dummy
scoreboard objectives add graves.tmp dummy
