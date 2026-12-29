# Game time from which an animal may be fed again / scratch values (names starting with #)
scoreboard objectives add trough.next dummy
scoreboard objectives add trough.tmp dummy
schedule function trough:check 5s
