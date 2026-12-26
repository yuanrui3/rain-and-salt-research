# One common transfer versus independent site histories

The [protocol](SharedArchivePlan.md) allows an optional final action at each of 16 sites. The deficit counts maps lost to equivalence out of 5,559,936. Growth is relative to horizon zero. Product bits round once for all independent sites. Separate bits round at each site.

| Decoder | Precision | h | Largest site | Common classes | Common bits | Deficit | Growth | Product bits | Separate bits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| neural | 8 | 0 | 4047072 | 5559935 | 23 | 1 | 0 | 345 | 349 |
| neural | 8 | 1 | 4777141 | 5559936 | 23 | 0 | 1 | 350 | 357 |
| neural | 12 | 0 | 5226995 | 5559934 | 23 | 2 | 0 | 356 | 367 |
| neural | 12 | 1 | 5340329 | 5559936 | 23 | 0 | 2 | 356 | 368 |
| analytic | 8 | 0 | 4027757 | 5559933 | 23 | 3 | 0 | 345 | 350 |
| analytic | 8 | 1 | 4786218 | 5559936 | 23 | 0 | 3 | 350 | 358 |
| analytic | 12 | 0 | 5213064 | 5559934 | 23 | 2 | 0 | 355 | 365 |
| analytic | 12 | 1 | 5325762 | 5559936 | 23 | 0 | 2 | 356 | 366 |
| base | 8 | 0 | 941102 | 941102 | 20 | 4618834 | 0 | 318 | 320 |
| base | 8 | 1 | 1393800 | 1393800 | 21 | 4166136 | 452698 | 327 | 336 |
| base | 12 | 0 | 1310039 | 1310039 | 21 | 4249897 | 0 | 326 | 336 |
| base | 12 | 1 | 1393258 | 1393258 | 21 | 4166678 | 83219 | 327 | 336 |

The eight-bit neural comparison at horizon zero met the width criterion. Full map separation requires zero deficit. Sharing changes which histories are possible, so the width difference is not a compression gain on identical data.

Run `python contact/shared_archive_score.py` from the repository root.
