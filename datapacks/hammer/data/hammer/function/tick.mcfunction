# Nothing but these checks runs until somebody uses a pickaxe
execute as @a[scores={hammer.iron=1..}] at @s run function hammer:used
execute as @a[scores={hammer.diamond=1..}] at @s run function hammer:used
execute as @a[scores={hammer.netherite=1..}] at @s run function hammer:used
