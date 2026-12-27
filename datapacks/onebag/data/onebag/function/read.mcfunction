# As a player: now = their items
data modify storage onebag:t me set from entity @s
data modify storage onebag:t now set value {inv: [], eq: {}}
data modify storage onebag:t now.inv set from storage onebag:t me.Inventory
data modify storage onebag:t now.eq set from storage onebag:t me.equipment
