# Three ways to spend the same bit

Each of the three schedule labels below leaves **128,000** timed comparisons. Each costs one bit. Yet one makes the weather-order question answerable with seven raw bytes and another leaves it impossible even with all 64.

| What the bit records | Smallest raw selection | Total bits | Padded bytes |
|---|---:|---:|---:|
| Was the skip processed in one step? | 7 | 57 | 8 |
| Was it processed in four steps? | Impossible | — | — |
| Was it processed continuously? | 9 | 73 | 10 |

The [full-panel failures](RankBand.md) compare one step with continuous replay. Asking about four steps gives the same answer in both explanations. It leaves the difficult comparisons intact. The other two questions separate those explanations, but they leave different sets of pairs to distinguish with brightness readings.

The first one-step design uses positions 2, 3, 4, 22, 32, 41 and 61. Keeping the full schedule needs seven raw bytes as well. The distinction between one bit and two disappears when a record is padded to whole bytes.

## Time labels

Each bit isolating one of the five times leaves 156,672 comparisons. Isolating the first time needs 11 raw bytes and isolating the last needs 12. Isolating an interior time leaves the question impossible. Combining one time bit with one schedule bit leaves 87,040 comparisons under every one of the 15 rules. Five rules need seven bytes, one needs eight, four need nine, one needs eleven, one needs twelve and three cannot succeed.

The [report](rank-group.txt) lists time indices 0–4 for 15, 85, 120, 155 and 225 seconds. Schedule indices 0–2 denote one step, four steps and continuous replay. The index −1 omits a bit. FF, FT, TF and TT give counts within each joint label, time bit first. The summary code 65 means impossible. Failure witnesses give gain and two row identifiers, each equal to 96 times the time index plus the candidate index.

The [plan](RankGroupPlan.md) changes only the labels from the [fixed comparison](RankBit.md). The [calculation](rank_group.py) groups constraints by ordered pairs of times and schedules. It checks each proposed record independently by inverting the quantization intervals, verifies direct witnesses for impossibilities and rejects smaller sizes using exact comparisons on a finite set of gains. The design is retrospective, with no estimate for unseen weather or unreliable labels.

[Can any time and schedule label beat seven raw bytes?](RankGraph.md)
