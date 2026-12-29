# The tag supports_crops also allows planting on real dirt paths: take that back
advancement revoke @s only scarecrow:planted
scoreboard players set @s scarecrow.tmp 100
execute at @s anchored eyes positioned ^ ^ ^ run function scarecrow:ray
