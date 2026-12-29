function events:stop
tellraw @a[scores={lang.de=1}] [{text: "★ ", color: "aqua"}, {text: "Die Glücksstunde beim Angeln ist vorbei.", color: "gray"}]
tellraw @a[scores={lang.de=0}] [{text: "★ ", color: "aqua"}, {text: "The lucky fishing hour is over.", color: "gray"}]
