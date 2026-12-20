# Which bank marks survive uncertainty in the terrain?

**Three of 360 water histories retained an effect of opening time on every admissible terrain.** Another 58 depended on the terrain and 299 never showed a difference. On a single terrain the number of affected histories ranged from 3 to 59. Each history compared a passage open throughout with one opened just before tick 4. The final geometry and the water levels matched within each pair.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/9a3f6090b9e5cbf9f62e5f0a5b3031f32dace95a/spill/DatumPlan.md) · [Exact counts and attaining masks](datum.txt) · [Original test](GateResults.md)

## Why three survived

The three water-level sequences were (2,4,2,0,0,0), (3,0,2,0,0,0) and (3,4,2,0,0,0). They share a pulse at level 2 just before the edit and no later water. At tick 3, the two far-bank sites (2,1) and (3,1) can be reached through the open passage. The entire path along row 1, including the open crest, has nominal height 1. Even raising it by any amount below 1 leaves it accessible. Every closed crossing has nominal height 3, so even lowering it by any amount below 1 leaves it blocked. Opening one tick later misses that pulse.

A wet tick resets moisture to 1 and a dry tick halves it. These sites therefore finish at 1/8 in the always-open branch and at most 1/16 in the other branch. These six history–site differences were the only ones that persisted across all maps.

## A stricter contact test can produce more differences

In the original graph a path at exactly the water level counts as wet. Requiring positive depth along the entire path raised the affected count from 5 to 59. Only three histories were shared. The stricter rule removes some wettings, including wettings that would have erased earlier differences.

For example, take the levels (0,0,3,0,0,2) and site (2,0) at height 2. Counting contact, the level-3 pulse crosses the closed wall too, and level 2 wets the site again after the passage opens. Under strict comparison, the first pulse can reach that site only through the open passage. The last pulse just touches the site. Final moisture is 1/8 versus zero.

| Histories | Pairs | Minimum | Maximum | Every map | Some maps only | No map | Contact | Positive depth | Both controls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 360 | 3 | 59 | 3 | 58 | 299 | 5 | 59 | 3 |
| Positive spill | 180 | 2 | 4 | 2 | 2 | 176 | 4 | 2 | 2 |
| Zero spill | 180 | 1 | 57 | 1 | 56 | 123 | 1 | 57 | 1 |

| History–site observations | Every map | Some maps only | No map | Contact | Positive depth | Both controls |
|---|---:|---:|---:|---:|---:|---:|
| All | 6 | 360 | 5,394 | 22 | 240 | 10 |
| Positive spill | 4 | 12 | 2,864 | 16 | 4 | 4 |
| Zero spill | 2 | 348 | 2,530 | 6 | 236 | 6 |

Both controls can agree without certifying robustness. They share ten affected history–site observations, but only six survive every map. We optimized the two spill groups independently. Their maxima sum to 61, which no one map achieves.

## Keeping a single map across histories

Each of 16 vertices and seven wall crests has its own static offset of magnitude strictly less than one stage unit. The same offset follows the moving crest in both positions. Stages are integers, so only a positive offset changes whether an exact tie passes. The 8,388,608 sign assignments cover all possible decisions in the stated box. No probability distribution was assumed.

The smallest attaining masks for the pooled minimum and maximum are 2 and 2031744. Mask 2 raises only the source. The maximizing mask raises vertex (1,3) and the five wall crossings whose left endpoint is in rows 0 through 2. The [bit order](DatumPlan.md) also specifies the ties for the subgroup witnesses in [the archive](datum.txt).

The first calculation grouped identical reachable sets at a given water level and replayed moisture forward. An independent disjoint-set calculation visited every sign assignment in batches and scanned backward for the last wetting. Direct graph replays verified every extremal witness, both controls and the original spill counts. The two calculations also agreed on which individual histories and sites could differ.

Run `python spill/test_datum.py`, `python spill/datum_groups.py`, `python spill/datum.py` and `python spill/audit_datum.py` from the repository root.

These are counts in a small constructed problem with prescribed water levels and instantaneous connectivity. The experiment measures sensitivity to ties. It estimates neither real flood probabilities nor differences in rendered appearance. It does not model channel width, travel time, water retained behind a closing gate or feedback on the water level.
