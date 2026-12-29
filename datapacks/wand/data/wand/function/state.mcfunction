$execute if block ~ ~ ~ #$(tag)[$(state)] run data modify storage wand:tmp row merge value {match: "$(state)", dry: "$(state)", wet: "$(state),waterlogged=true"}
