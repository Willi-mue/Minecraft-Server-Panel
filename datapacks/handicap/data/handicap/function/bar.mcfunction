# As a player: the own handicaps above the hotbar. The list at the right edge cannot show them, it is the same for everybody
function handicap:own
execute if data storage handicap:tmp own[1] run title @s[scores={lang.de=0}] actionbar [{text: "✖ ", color: "gold"}, {nbt: "own[].en", storage: "handicap:tmp", interpret: true, separator: {text: " · ", color: "gray"}, color: "red"}]
execute if data storage handicap:tmp own[0] unless data storage handicap:tmp own[1] run title @s[scores={lang.de=0}] actionbar [{text: "✖ ", color: "gold"}, {nbt: "own[0].en", storage: "handicap:tmp", interpret: true, color: "red"}, {text: " – ", color: "gray"}, {nbt: "own[0].ent", storage: "handicap:tmp", interpret: true, color: "white"}]
execute unless data storage handicap:tmp own[0] run title @s[scores={lang.de=0}] actionbar {text: "★ No handicap", color: "green"}
execute if data storage handicap:tmp own[1] run title @s[scores={lang.de=1}] actionbar [{text: "✖ ", color: "gold"}, {nbt: "own[].de", storage: "handicap:tmp", interpret: true, separator: {text: " · ", color: "gray"}, color: "red"}]
execute if data storage handicap:tmp own[0] unless data storage handicap:tmp own[1] run title @s[scores={lang.de=1}] actionbar [{text: "✖ ", color: "gold"}, {nbt: "own[0].de", storage: "handicap:tmp", interpret: true, color: "red"}, {text: " – ", color: "gray"}, {nbt: "own[0].det", storage: "handicap:tmp", interpret: true, color: "white"}]
execute unless data storage handicap:tmp own[0] run title @s[scores={lang.de=1}] actionbar {text: "★ Kein Handicap", color: "green"}
