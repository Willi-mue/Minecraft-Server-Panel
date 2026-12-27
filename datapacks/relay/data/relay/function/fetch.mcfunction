# As a watcher far from the runner or in another dimension
execute if data entity @s {Health: 0.0f} run return 0
execute at @a[tag=relay.run, limit=1] run tp @s ^ ^2 ^-4
