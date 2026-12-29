# Fresh night: about one in five nights gets an event, half bad (rolls 1..4), half good (5..8).
# Nothing happens without a player online; an event that was forced into the day carries on.
execute unless score #on events.state matches 1 run return 0
execute unless score #kind events.state matches 0 run return 0
execute unless entity @a run return 0
execute store result score #r events.state run random value 1..40
execute if score #r events.state matches 1..2 run function events:begin/blood_moon
execute if score #r events.state matches 3..4 run function events:begin/fog
execute if score #r events.state matches 5 run function events:begin/double_xp
execute if score #r events.state matches 6 run function events:begin/golden_harvest
execute if score #r events.state matches 7 run function events:begin/fishing
execute if score #r events.state matches 8 run function events:begin/shooting_stars
