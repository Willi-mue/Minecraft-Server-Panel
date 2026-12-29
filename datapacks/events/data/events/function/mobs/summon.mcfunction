execute store result score #pick events.state run random value 1..3
execute if score #pick events.state matches 1 run summon minecraft:zombie ~ ~ ~ {Tags: ["events.mob", "events.new"]}
execute if score #pick events.state matches 2 run summon minecraft:skeleton ~ ~ ~ {Tags: ["events.mob", "events.new"]}
execute if score #pick events.state matches 3 run summon minecraft:spider ~ ~ ~ {Tags: ["events.mob", "events.new"]}
