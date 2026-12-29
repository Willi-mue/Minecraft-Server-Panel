# Language of the chat messages: lang.de 0 = English, 1 = German (default); shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add lang.left minecraft.custom:minecraft.leave_game
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# #own1..5: id of the elite a bossbar belongs to (0 = free), #nether 1 = somebody was in the Nether
scoreboard objectives add elite.state dummy
scoreboard objectives add elite.id dummy
scoreboard objectives add elite.k.zombie minecraft.killed_by:minecraft.zombie
scoreboard objectives add elite.k.husk minecraft.killed_by:minecraft.husk
scoreboard objectives add elite.k.drowned minecraft.killed_by:minecraft.drowned
scoreboard objectives add elite.k.skeleton minecraft.killed_by:minecraft.skeleton
scoreboard objectives add elite.k.stray minecraft.killed_by:minecraft.stray
scoreboard objectives add elite.k.bogged minecraft.killed_by:minecraft.bogged
scoreboard objectives add elite.k.parched minecraft.killed_by:minecraft.parched
scoreboard objectives add elite.k.creeper minecraft.killed_by:minecraft.creeper
scoreboard objectives add elite.k.spider minecraft.killed_by:minecraft.spider
scoreboard objectives add elite.k.cave_spider minecraft.killed_by:minecraft.cave_spider
scoreboard objectives add elite.k.wither_skeleton minecraft.killed_by:minecraft.wither_skeleton
scoreboard objectives add elite.k.blaze minecraft.killed_by:minecraft.blaze
scoreboard objectives add elite.k.hoglin minecraft.killed_by:minecraft.hoglin
scoreboard objectives add elite.k.piglin_brute minecraft.killed_by:minecraft.piglin_brute
bossbar add elite:1 ""
execute unless score #own1 elite.state matches 0.. run scoreboard players set #own1 elite.state 0
bossbar add elite:2 ""
execute unless score #own2 elite.state matches 0.. run scoreboard players set #own2 elite.state 0
bossbar add elite:3 ""
execute unless score #own3 elite.state matches 0.. run scoreboard players set #own3 elite.state 0
bossbar add elite:4 ""
execute unless score #own4 elite.state matches 0.. run scoreboard players set #own4 elite.state 0
bossbar add elite:5 ""
execute unless score #own5 elite.state matches 0.. run scoreboard players set #own5 elite.state 0
function elite:names
