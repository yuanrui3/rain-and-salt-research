# One stream for both normals and roughness

The [payload estimate](RoughPair.md) matched a complete byte replay. Each synthetic field took **45,100 bytes** for 5,248 ordered pairs. With 328 tiles, the stream uses 328 × (12 + 16 × 68) bits. Tile boundaries can fall halfway through a byte. [Reusing repeated tiles](TileReuse.md) reduced this to 18,846–24,356 bytes with indexed access.

The decoder recovered both normals and roughness from the bytes and the fixed format alone. Across four training fields, maximum endpoint errors were below 0.00931° and 0.000502 respectively. Relative RMS drift errors were below 5.44% for normals and 5.54% for roughness. Both numerical reconstructions matched the decoded values within 10⁻¹².

The decoder rejected a missing byte, an extra byte and a reserved header value. Swapping the first two whole tiles passed syntax checks in all four fields and changed 64 registered endpoint records in each. Keep independent site and schedule identifiers when moving records. The stream assumes the original order and contains no such identifiers.

See the [plan](MaterialRecordPlan.md), [format](material_record.py), [fault checks](material_check.py) and [field results](material-check.txt). The records describe paired predictions under two weather orders. They exclude model weights, terrain, timing, metadata and device alignment.
