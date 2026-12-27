# As and at a player with an empty inventory, carrier entity present: relay:tmp b.inv and b.eq -> slots
function relay:slot {from: "inv[{Slot: 0b}]", slot: "container.0"}
function relay:slot {from: "inv[{Slot: 1b}]", slot: "container.1"}
function relay:slot {from: "inv[{Slot: 2b}]", slot: "container.2"}
function relay:slot {from: "inv[{Slot: 3b}]", slot: "container.3"}
function relay:slot {from: "inv[{Slot: 4b}]", slot: "container.4"}
function relay:slot {from: "inv[{Slot: 5b}]", slot: "container.5"}
function relay:slot {from: "inv[{Slot: 6b}]", slot: "container.6"}
function relay:slot {from: "inv[{Slot: 7b}]", slot: "container.7"}
function relay:slot {from: "inv[{Slot: 8b}]", slot: "container.8"}
function relay:slot {from: "inv[{Slot: 9b}]", slot: "container.9"}
function relay:slot {from: "inv[{Slot: 10b}]", slot: "container.10"}
function relay:slot {from: "inv[{Slot: 11b}]", slot: "container.11"}
function relay:slot {from: "inv[{Slot: 12b}]", slot: "container.12"}
function relay:slot {from: "inv[{Slot: 13b}]", slot: "container.13"}
function relay:slot {from: "inv[{Slot: 14b}]", slot: "container.14"}
function relay:slot {from: "inv[{Slot: 15b}]", slot: "container.15"}
function relay:slot {from: "inv[{Slot: 16b}]", slot: "container.16"}
function relay:slot {from: "inv[{Slot: 17b}]", slot: "container.17"}
function relay:slot {from: "inv[{Slot: 18b}]", slot: "container.18"}
function relay:slot {from: "inv[{Slot: 19b}]", slot: "container.19"}
function relay:slot {from: "inv[{Slot: 20b}]", slot: "container.20"}
function relay:slot {from: "inv[{Slot: 21b}]", slot: "container.21"}
function relay:slot {from: "inv[{Slot: 22b}]", slot: "container.22"}
function relay:slot {from: "inv[{Slot: 23b}]", slot: "container.23"}
function relay:slot {from: "inv[{Slot: 24b}]", slot: "container.24"}
function relay:slot {from: "inv[{Slot: 25b}]", slot: "container.25"}
function relay:slot {from: "inv[{Slot: 26b}]", slot: "container.26"}
function relay:slot {from: "inv[{Slot: 27b}]", slot: "container.27"}
function relay:slot {from: "inv[{Slot: 28b}]", slot: "container.28"}
function relay:slot {from: "inv[{Slot: 29b}]", slot: "container.29"}
function relay:slot {from: "inv[{Slot: 30b}]", slot: "container.30"}
function relay:slot {from: "inv[{Slot: 31b}]", slot: "container.31"}
function relay:slot {from: "inv[{Slot: 32b}]", slot: "container.32"}
function relay:slot {from: "inv[{Slot: 33b}]", slot: "container.33"}
function relay:slot {from: "inv[{Slot: 34b}]", slot: "container.34"}
function relay:slot {from: "inv[{Slot: 35b}]", slot: "container.35"}
function relay:slot {from: "eq.head", slot: "armor.head"}
function relay:slot {from: "eq.chest", slot: "armor.chest"}
function relay:slot {from: "eq.legs", slot: "armor.legs"}
function relay:slot {from: "eq.feet", slot: "armor.feet"}
function relay:slot {from: "eq.offhand", slot: "weapon.offhand"}
kill @e[type=minecraft:item_display, tag=relay.hold]
