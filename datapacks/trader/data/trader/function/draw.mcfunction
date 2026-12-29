$data modify storage trader:tmp name set from storage trader:tmp list[$(i)]
$data remove storage trader:tmp list[$(i)]
function trader:tag with storage trader:tmp
