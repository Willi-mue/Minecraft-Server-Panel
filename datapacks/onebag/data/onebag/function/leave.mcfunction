# As a member who is now in creative or spectator mode: the bag stays with the others
function onebag:empty
scoreboard players set @s onebag.in 0
tellraw @s[scores={lang.de=0}] [{"text": "✦ ", "color": "gold"}, {"text": "You left the shared inventory. In survival mode you get it back.", "color": "yellow"}]
tellraw @s[scores={lang.de=1}] [{"text": "✦ ", "color": "gold"}, {"text": "Du bist raus aus dem gemeinsamen Inventar. Im Überlebensmodus bekommst du es wieder.", "color": "yellow"}]
