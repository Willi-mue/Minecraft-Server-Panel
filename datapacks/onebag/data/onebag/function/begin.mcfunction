# First change of this sync. c = the new bag, touch = slots to send, G = gains and D = losses that
# could not go straight into the bag because somebody else changed the same slot
scoreboard players set #dirty onebag.t 1
data modify storage onebag:t c set from storage onebag:bag s
data modify storage onebag:t touch set value {}
data modify storage onebag:t G set value []
data modify storage onebag:t D set value []
