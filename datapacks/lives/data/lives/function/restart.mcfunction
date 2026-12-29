# From the menu
function lives:run_start
tellraw @a[scores={lang.de=0}] [{"text": "❤ ", "color": "red"}, {"text": "New lives for the team: ", "color": "gray"}, {"score": {"name": "#lives", "objective": "lives.tmp"}, "color": "white"}]
tellraw @a[scores={lang.de=1}] [{"text": "❤ ", "color": "red"}, {"text": "Neue Leben fürs Team: ", "color": "gray"}, {"score": {"name": "#lives", "objective": "lives.tmp"}, "color": "white"}]
