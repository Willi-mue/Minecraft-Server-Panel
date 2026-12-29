# The item modifier fills a head with the player's profile: the way to get a player name as plain text
$execute unless entity @a[scores={elite.k.$(t)=5..},distance=..128] run return 0
summon minecraft:item_display ~ ~ ~ {Tags: ["elite.tmp"], item: {id: "minecraft:player_head"}}
$execute as @p[scores={elite.k.$(t)=5..},distance=..128] run item modify entity @n[type=minecraft:item_display,tag=elite.tmp] contents elite:head
data modify storage elite:tmp p.name set from entity @n[type=minecraft:item_display,tag=elite.tmp] item.components."minecraft:profile".name
kill @e[type=minecraft:item_display,tag=elite.tmp]
function elite:mob/nightmare with storage elite:tmp p
$execute as @p[scores={elite.k.$(t)=5..},distance=..128] run function server:elite/dream
function server:elite/mark with storage server:elite
