tellraw @a[scores={lang.de=1}] [{text: "⚔ ", color: "gold"}, {nbt: "Item.components.\"minecraft:custom_name\"", entity: "@s", interpret: true, color: "white"}, {text: " hat ", color: "yellow"}, {nbt: "Item.components.\"minecraft:custom_data\".elite.a", entity: "@s", interpret: true, color: "gold"}, {text: " besiegt!", color: "yellow"}]
tellraw @a[scores={lang.de=0}] [{text: "⚔ ", color: "gold"}, {nbt: "Item.components.\"minecraft:custom_name\"", entity: "@s", interpret: true, color: "white"}, {text: " defeated ", color: "yellow"}, {nbt: "Item.components.\"minecraft:custom_data\".elite.n", entity: "@s", interpret: true, color: "gold"}, {text: "!", color: "yellow"}]
summon minecraft:experience_orb ~ ~ ~ {Value: 50s}
playsound minecraft:ui.toast.challenge_complete player @a[distance=..32] ~ ~ ~ 0.6 1
kill @s
