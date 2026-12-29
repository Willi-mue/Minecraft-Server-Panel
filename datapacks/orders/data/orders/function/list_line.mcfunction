$tellraw @s [{text: "  ", color: "gray"}, {score: {name: "#place", objective: "orders.state"}, color: "gray"}, {text: ". $(name)  ", color: "gray"}, {score: {name: "$(name)", objective: "orders.sum"}, color: "yellow"}]
$data remove storage orders:data rest[{name: "$(name)"}]
