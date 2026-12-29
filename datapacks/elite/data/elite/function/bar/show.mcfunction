$scoreboard players operation #own$(s) elite.state = @s elite.id
$scoreboard players set #live$(s) elite.state 1
$bossbar set elite:$(s) name {"selector": "@s"}
$bossbar set elite:$(s) color red
$execute store result bossbar elite:$(s) max run attribute @s minecraft:max_health get
$execute store result bossbar elite:$(s) value run data get entity @s Health
$bossbar set elite:$(s) players @a[distance=..32]
