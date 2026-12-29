# At the lower half of the partner. Only a whole leaf in the old state; one held by redstone
# (powered) stays as it is.
$execute unless block ~ ~ ~ minecraft:$(door)[half=lower,facing=$(facing),hinge=$(hinge),open=$(other),powered=false] run return 0
$execute unless block ~ ~1 ~ minecraft:$(door)[half=upper,facing=$(facing),hinge=$(hinge)] run return 0
# strict: a normal setblock would copy the old state back from the other half. The second one is
# normal, so that neighbours (observers) notice the door.
$setblock ~ ~ ~ minecraft:$(door)[half=lower,facing=$(facing),hinge=$(hinge),open=$(open),powered=false] strict
$setblock ~ ~1 ~ minecraft:$(door)[half=upper,facing=$(facing),hinge=$(hinge),open=$(open),powered=false]
return 1
