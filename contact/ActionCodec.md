# Encoding an action archive at the counted width

The [class count](ActionCount.md) gives a lower bound. The [reference codec](action_codec.py) attains it for one fixed table and horizon. It returns an integer rank. A fixed-width writer can store each rank in (C−1).bit_length() bits, including zero bits for a singleton. This excludes the table, indexing data and any byte padding.

## Assign one rank to each response

1. Reserve the first ranks for constant responses, one per distinct state label P. Choose the first state in each class as its representative.
2. Visit nonzero symbol starts i in increasing order. Let L(i) be the longest prefix of the suffix at i that also occurs at a smaller start, allowing overlap. A length k with nonzero last symbol is new precisely when k exceeds L(i). Assign it N−k+1 consecutive ranks for the possible input placements.
3. To encode a map, discard leading and trailing zero symbols in its slope. Advance the input placement by the number discarded on the left. For an empty remainder return the constant response rank. Otherwise find the earliest occurrence of the trimmed word and use its rank range and adjusted placement.
4. To decode, locate the start and length owning that range. Construct a map whose slope is exactly that occurrence at the recorded placement. The constant case uses the representative from step 1.

Every trimmed word is charged once, at its earliest occurrence. Every placement is reachable. This proves density, and the [response argument](ActionCount.md) shows that the reconstructed map answers all permitted queries exactly. Decoding can return a different map from the one supplied. Never use it to resume unrestricted simulation. For example, with F = (0,0,0,1) and horizon zero, constant maps to states 0 and 1 give identical responses. After one shared +1 their final action increments are zero and one.

The reference implementation uses a rolling row of common prefix lengths and one cumulative offset per start. The auxiliary index has linear size in the cap. The simple encoder can take quadratic time to locate a word, and decoding scans at most N candidate lengths. A table-dependent index may cost much more than the bits saved on one archive. No timing or engine savings are claimed.

Run `python contact/test_action_codec.py` for small-chain enumeration, invalid query checks and boundary ranks at cap 255 on invented tables.

## When does packing save bytes?

The [byte writer](action_pack.py) stores ranks least-significant bit first and pads only the last byte with zeros. The reader needs the same table, horizon, ordering convention and record count. It checks length, unused codes and final padding when fully consumed. The singleton alphabet needs an external count even for an empty payload. Neither this format nor the tests detect all changes to valid labels or the wrong table.

For m records sharing an index, the payload uses ceil(m × width / 8) bytes. Compare the [eight-bit neural site 0 example](ActionCountResults.md) at zero shared steps, with 2,976,317 action classes, to the [unrestricted map](RecoveryWindow.md) with 5,559,936 classes. These take 22 and 23 bits respectively. Either needs three bytes if stored separately. Dense packing saves one byte per eight records. If the action format alone needs eight extra bytes of metadata, 64 records break even and 72 records save one byte among whole groups of eight. The eight-byte overhead is illustrative. Both formats assume the same roughness table is already available for answering queries.

The implementation rebuilds the index from the table, so no index bytes are written. For cap N it retains N symbol entries, N prior lengths, N+1 offsets, N+1 state labels and up to N+1 representative indices in addition to the table. That is at most 5N+3 entries. Python object overhead, initialization time and working memory are outside the byte calculation. At a 23-bit action width there is no payload advantage over unrestricted maps.

Run `python contact/test_action_pack.py` to compare against integer packing, reject malformed records and replay queries with an independently rebuilt index.

For a collection of sites see [shared and independent updates](SharedArchive.md) and the [comparison protocol](SharedArchivePlan.md).
