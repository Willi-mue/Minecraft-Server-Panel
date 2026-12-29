# lang.de only exists with a pack that has chat messages; without it: German
$execute if score @s lang.de matches 0 run return run title @s actionbar {text: "$(en)", color: "red"}
$title @s actionbar {text: "$(de)", color: "red"}
