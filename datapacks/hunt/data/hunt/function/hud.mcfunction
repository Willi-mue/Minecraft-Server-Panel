# The list hangs on a team colour, so everybody can hide it alone: only members of hunt.show see it.
# Players in another team are left there and see no list. White looks like no team.
# While `run` shows its own list (same slot, team run.de), the team is gone and `run` can take its members
scoreboard players set #run hunt.state 0
execute if score #phase run.state matches 1..2 run scoreboard players set #run hunt.state 1
execute if score #run hunt.state matches 0 if score #keep run.tmp matches 1.. run scoreboard players set #run hunt.state 2
execute if score #run hunt.state matches 1.. run return run team remove hunt.show
team add hunt.show
team modify hunt.show color white
team modify hunt.show seeFriendlyInvisibles false
execute as @a[team=] unless score @s hunt.hide matches 1 run team join hunt.show
scoreboard objectives setdisplay sidebar.team.white hunt.points
