$tellraw @s[scores={lang.de=0}] [{text: "  $(n). ", color: "gray", hover_event: {action: "show_text", value: $(en)}}, {text: "$(time)", color: "white"}, {text: "$(sign)$(diff)", color: "$(color)"}]
$tellraw @s[scores={lang.de=1}] [{text: "  $(n). ", color: "gray", hover_event: {action: "show_text", value: $(de)}}, {text: "$(time)", color: "white"}, {text: "$(sign)$(diff)", color: "$(color)"}]
