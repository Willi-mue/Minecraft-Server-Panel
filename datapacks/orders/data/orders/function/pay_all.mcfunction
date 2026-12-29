execute unless data storage orders:data scan[0] run return 0
function orders:pay with storage orders:data scan[0]
data remove storage orders:data scan[0]
function orders:pay_all
