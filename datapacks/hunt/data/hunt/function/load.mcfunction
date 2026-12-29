# Language of the chat messages: lang.de 0 = English, 1 = German (default); lang.left = left the
# server since the last hello; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add lang.left minecraft.custom:minecraft.leave_game
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# Hide the list at the right edge, show it again (any player, no op needed)
scoreboard objectives add jagd_aus trigger
scoreboard objectives add jagd_an trigger
scoreboard objectives add hunt_off trigger
scoreboard objectives add hunt_on trigger
scoreboard objectives add hunt.hide dummy
# This round: points (the list), kills already counted, leader (2 = announced). hunt.kills (kills of
# the wanted mob) is created anew by every round, see start
scoreboard objectives add hunt.points dummy
scoreboard objectives modify hunt.points numberformat styled {color: "yellow"}
scoreboard objectives add hunt.seen dummy
scoreboard objectives add hunt.lead dummy
# All rounds, read by the panel's hall of fame: rounds won, points, crown = round of the crown its
# owner has. They survive uninstall. `#round hunt.wins` = number of the round
scoreboard objectives add hunt.wins dummy
scoreboard objectives add hunt.total dummy
scoreboard objectives add hunt.crown dummy
# Winner who still has to get the crown (was offline or dead)
scoreboard objectives add hunt.due dummy
# #days left, #top points, #night, #nether / #end = somebody has been there, #run = list of `run` is on
scoreboard objectives add hunt.state dummy
# The mobs a round can ask for (id = entity type; also a criterion in advancement/elite.json)
data modify storage hunt:data overworld set value [{id: "zombie"}, {id: "skeleton"}, {id: "creeper"}, {id: "spider"}, {id: "enderman"}, {id: "witch"}, {id: "drowned"}, {id: "husk"}, {id: "stray"}, {id: "slime"}, {id: "phantom"}, {id: "pillager"}]
data modify storage hunt:data nether set value [{id: "blaze"}, {id: "ghast"}, {id: "magma_cube"}, {id: "piglin"}, {id: "zombified_piglin"}, {id: "hoglin"}, {id: "wither_skeleton"}]
data modify storage hunt:data end set value [{id: "shulker"}]
