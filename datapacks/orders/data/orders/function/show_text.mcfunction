$tellraw @s[scores={lang.de=0}] [{text: "✉ Server order: ", color: "gold"}, {text: "$(en)  ", color: "white", bold: true}, {score: {name: "#sum", objective: "orders.state"}, color: "green"}, {text: " / ", color: "gray"}, {score: {name: "#goal", objective: "orders.state"}, color: "white"}]
$tellraw @s[scores={lang.de=1}] [{text: "✉ Server-Auftrag: ", color: "gold"}, {text: "$(de)  ", color: "white", bold: true}, {score: {name: "#sum", objective: "orders.state"}, color: "green"}, {text: " / ", color: "gray"}, {score: {name: "#goal", objective: "orders.state"}, color: "white"}]
execute if score #on orders.state matches 1 run tellraw @s[scores={lang.de=0}] [{text: "  Days left: ", color: "gray"}, {score: {name: "#days", objective: "orders.state"}, color: "white"}]
execute if score #on orders.state matches 1 run tellraw @s[scores={lang.de=1}] [{text: "  Tage übrig: ", color: "gray"}, {score: {name: "#days", objective: "orders.state"}, color: "white"}]
execute if score #on orders.state matches 2 run tellraw @s[scores={lang.de=0}] [{text: "  Done! ", color: "green"}, {text: "Days until the next order: ", color: "gray"}, {score: {name: "#days", objective: "orders.state"}, color: "white"}]
execute if score #on orders.state matches 2 run tellraw @s[scores={lang.de=1}] [{text: "  Geschafft! ", color: "green"}, {text: "Tage bis zum nächsten Auftrag: ", color: "gray"}, {score: {name: "#days", objective: "orders.state"}, color: "white"}]
# The ten best helpers
data modify storage orders:data rest set from storage orders:data players
scoreboard players set #place orders.state 0
function orders:list
execute if score #on orders.state matches 1 run tellraw @s[scores={lang.de=0}] {text: "  Hand in: rename a barrel to \"Order\" on an anvil, place it, open it and put the items in. They count for whoever opened it last. Only plain items without a name or enchantment.", color: "gray"}
execute if score #on orders.state matches 1 run tellraw @s[scores={lang.de=1}] {text: "  Abgeben: ein Fass im Amboss in „Auftrag“ umbenennen, aufstellen, öffnen und hineinlegen. Es zählt für den, der es zuletzt geöffnet hat. Nur normale Items ohne Namen oder Verzauberung.", color: "gray"}
