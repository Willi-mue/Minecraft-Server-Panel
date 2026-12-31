function run:summary_goal {id: "iron", en: "Iron", de: "Eisen"}
function run:summary_goal {id: "nether", en: "Nether", de: "Nether"}
function run:summary_goal {id: "fortress", en: "Nether fortress", de: "Netherfestung"}
function run:summary_goal {id: "blaze", en: "Blaze rod", de: "Lohenrute"}
function run:summary_goal {id: "stronghold", en: "Stronghold", de: "Festung mit Endportal"}
function run:summary_goal {id: "end", en: "The End", de: "Das Ende"}
tellraw @a[scores={lang.de=0}] ["", {"text": "  Time: ", "color": "gray"}, {"nbt": "time", "storage": "run:data", "interpret": true, "color": "white"}, {"text": "   Deaths: ", "color": "gray"}, {"score": {"name": "#all", "objective": "run.deaths"}, "color": "white"}]
tellraw @a[scores={lang.de=1}] ["", {"text": "  Zeit: ", "color": "gray"}, {"nbt": "time", "storage": "run:data", "interpret": true, "color": "white"}, {"text": "   Tode: ", "color": "gray"}, {"score": {"name": "#all", "objective": "run.deaths"}, "color": "white"}]
function run:award {obj: "run.kills", icon: "⚔", en: "Monster hunter", de: "Monsterjäger", unit_en: "kills", unit_de: "Kills"}
function run:award {obj: "run.deaths", icon: "☠", en: "Unluckiest", de: "Pechvogel", unit_en: "deaths", unit_de: "Tode"}
function run:award {obj: "run.jumps", icon: "↑", en: "Bunny", de: "Hüpfer", unit_en: "jumps", unit_de: "Sprünge"}
