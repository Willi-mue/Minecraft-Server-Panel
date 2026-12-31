$data modify storage run:data row.en append value {text: "\n$(goal_en): ", color: "gray", extra: [{text: "$(time)", color: "white"}, {text: "$(sign)$(diff)", color: "$(color)"}]}
$data modify storage run:data row.de append value {text: "\n$(goal_de): ", color: "gray", extra: [{text: "$(time)", color: "white"}, {text: "$(sign)$(diff)", color: "$(color)"}]}
