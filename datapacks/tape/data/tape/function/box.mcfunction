# The 12 edges. ".0": a whole number would mean the middle of the block
$execute positioned $(x0).0 $(y0).0 $(z0).0 run function tape:edge {n: $(nx), x: $(sx), y: 0, z: 0}
$execute positioned $(x0).0 $(y0).0 $(z1).0 run function tape:edge {n: $(nx), x: $(sx), y: 0, z: 0}
$execute positioned $(x0).0 $(y1).0 $(z0).0 run function tape:edge {n: $(nx), x: $(sx), y: 0, z: 0}
$execute positioned $(x0).0 $(y1).0 $(z1).0 run function tape:edge {n: $(nx), x: $(sx), y: 0, z: 0}
$execute positioned $(x0).0 $(y0).0 $(z0).0 run function tape:edge {n: $(ny), x: 0, y: $(sy), z: 0}
$execute positioned $(x0).0 $(y0).0 $(z1).0 run function tape:edge {n: $(ny), x: 0, y: $(sy), z: 0}
$execute positioned $(x1).0 $(y0).0 $(z0).0 run function tape:edge {n: $(ny), x: 0, y: $(sy), z: 0}
$execute positioned $(x1).0 $(y0).0 $(z1).0 run function tape:edge {n: $(ny), x: 0, y: $(sy), z: 0}
$execute positioned $(x0).0 $(y0).0 $(z0).0 run function tape:edge {n: $(nz), x: 0, y: 0, z: $(sz)}
$execute positioned $(x0).0 $(y1).0 $(z0).0 run function tape:edge {n: $(nz), x: 0, y: 0, z: $(sz)}
$execute positioned $(x1).0 $(y0).0 $(z0).0 run function tape:edge {n: $(nz), x: 0, y: 0, z: $(sz)}
$execute positioned $(x1).0 $(y1).0 $(z0).0 run function tape:edge {n: $(nz), x: 0, y: 0, z: $(sz)}
