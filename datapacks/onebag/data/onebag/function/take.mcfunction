$data modify storage onebag:t v set from storage onebag:t c.$(s)
execute unless function onebag:match run return 0
$data modify storage onebag:t touch.$(s) set value 1b
$execute store result storage onebag:t c.$(s).count int 1 run scoreboard players get #v onebag.t
$execute if score #v onebag.t matches 0 run data modify storage onebag:t c.$(s) set value {}
