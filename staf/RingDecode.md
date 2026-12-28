# An extra light can mislead a nearest-template decoder

Every unperturbed reading gave the correct weather order. With up to 1% error per reading, **adding the overhead light lowered the worst decision margin in all 384 matched comparisons**. This happened even though the allowable observations for opposing histories never overlapped.

Here gain is known and fixed at one. The [earlier ambiguity experiment](RingCut.md) let it vary. We reuse the same 16 synthetic training surfaces, 16 registered sites, three update schedules and two orders AB and BA. The reference material and the neural approximation each generate 96 panels. Each linear reading is perturbed before rounding to eight bits.

For a given surface, a bank contains three nominal templates per order, one per schedule. All six come from the indicated bank material. Score a template by the largest absolute code difference over all its readings. Each order gets its best template score. The margin is the opposing score minus the correct score. A positive margin is correct, zero is a tie and a negative margin selects the wrong history.

## How many panels remain correct under every allowed perturbation?

| Lamps | Actual material | Bank | Strictly correct | Tie at worst | Wrong possible | Entire surfaces strictly correct |
|---:|---|---|---:|---:|---:|---:|
| 4 | Either | Either | 89 | 7 | 0 | 9 |
| 5 | Reference | Reference | 6 | 70 | 20 | 0 |
| 5 | Reference | Neural | 6 | 70 | 20 | 0 |
| 5 | Neural | Reference | 4 | 73 | 19 | 0 |
| 5 | Neural | Neural | 5 | 72 | 19 | 0 |

The four-lamp row holds separately for all four material combinations. Each row counts 96 panels and 16 surfaces. An entire surface passes only if all six histories and schedules are strictly correct. The [output](ring-decode.txt) gives transition tables in row-major correct, tie, wrong order. For example, changing from reference to neural templates on five-light reference panels turned three ties into possible errors and three possible errors into ties. The aggregate counts miss this exchange.

## How to certify the worst case

Every independently perturbed reading can attain a contiguous interval of integer codes. Together the intervals form a box. For each opposing template and possible integer radius r, intersect the observation box with that template's maximum-distance ball. This leaves another box.

To enforce correct-order score at least t, each correct template must differ by at least t on some coordinate. As we visit coordinates, retain the subsets of templates already meeting this condition and one witness for each subset. Every code in the interval is tried. Two partial assignments with the same subset have identical future possibilities. For each radius, maximize t. Minimizing r − t gives the worst margin because a minimizing observation is included at the radius of its own nearest opposing template.

An independent count uses inclusion-exclusion to remove the union of correct-template balls from the opposing region. The [calculation](ring_decode.py) checks both decisions and constructs admissible pre-rounding readings. Small exhaustive cases include an interior optimum.

Why can the data distinguish the histories when the decoder fails? Each actual box was disjoint from all six opposing boxes, including those of the other material. An observation can be close to a nominal opposing template in raw code distance even if one of its coordinates is impossible for that template. The [plan](RingDecodePlan.md) tests this decision rule on inspected synthetic inputs. The counts are worst cases, not estimates of error frequency.

[Using attainable readings](RingBoxDecode.md) changes the decision without dropping the overhead lamp.
