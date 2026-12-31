# Ping in ms per player. No command can read it: the panel writes it every 5 seconds (panel/src/server.rs,
# feed_pings; Paper only) as `data get storage ping:tmp one <ms>`, a query that shows nothing to the operators
scoreboard objectives add ping.ms dummy {text: "Ping"}
scoreboard objectives add ping.tmp dummy
data modify storage ping:tmp one set value 1
scoreboard objectives setdisplay list ping.ms
