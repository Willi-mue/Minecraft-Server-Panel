# After scatter: under the open sky they come from above
execute as @e[tag=wheel.fresh] at @s if predicate wheel:sky run tp @s ~ ~12 ~
tag @e[tag=wheel.fresh] remove wheel.fresh
