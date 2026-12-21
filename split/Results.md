# Can the same test hold out storms, surfaces and camera paths?

**Assign sources before crossing them.** Suppose we have four storm families, four initial surfaces and four camera paths. Rendering every combination gives 64 examples. If we must use every example in either training or test, there is no way to put a single example in the test set while keeping all three of its sources out of training and leaving training nonempty.

This is a check on a proposed design with invented identifiers. It reads no observations, model scores or evaluation assignments.

[Plan](Plan.md) · [Checker](audit.py) · [Independent enumeration](test_audit.py) · [Results](counts.txt) · [Figure code](figure.py)

![A complete crossing is inseparable. Two blocks of eight allow a joint holdout. A seventeenth example connects the two blocks.](design.svg)

## The source of the constraint

Each example in the diagram contains two histories, two update schedules and two methods. Keeping the eight variants together protects the paired comparison. It does not prevent another example from sharing the same initial surface. If that surface occurs in both sets, a claim of transfer to a new surface fails even if no exact combination recurs.

Connect two examples whenever they share a protected source. All examples in a connected component must go to the same side, since equality of assignments propagates along a path. Conversely, placing whole components on separate sides cannot split a declared source. This is an exact criterion for this binary assignment problem. It does not prove statistical independence.

For the middle design, partition each list of four sources into groups of two. Within each side, cross its two storms, two surfaces and two paths. This gives eight matched examples per side. The new orange example on the right uses a storm from the first group and a surface and path from the second. Including it under the same rule forces all 17 examples onto one side. Any plan using the full design for some other purpose must distinguish that purpose from the joint transfer claim.

With equal halves of three source lists, the two within-side crossings account for 2 × (1/2)³ = 1/4 of a full crossing. The other 48 combinations in this illustration mix sources from the two sides. They could address separate questions about partial transfer. They are outside the proposed two-way split. Using those observations for fitting or model selection could expose sources reserved for the joint test.

## Feasible sizes before rendering

| Invented design | Matched examples | Variant records | Component sizes | Allowed test counts |
|---|---:|---:|---|---|
| Full crossing | 64 | 512 | 64 | None |
| Separate crossings | 16 | 128 | 8, 8 | 8 |
| One example joins the crossings | 17 | 136 | 17 | None |
| Four linked, one separate | 5 | 40 | 1, 4 | 1 or 4 |
| The first linked example was used in training | 5 | 40 | 1, 4 | 1 |
| A parent observation links the final two groups | 5 | 40 | 5 | None |

The last two rows are separate changes to the four-plus-one case. With four linked examples, committing just one to training commits all four. To check a planned test count, start with the number already committed to test. For each free component, retain all existing counts and also add its size to each of them. Discard zero and the total. In the code one bit represents each count. This computation returns feasible sizes without choosing the cases that will be held out. Training and test commitments in one component are an error.

## Applying the check

For each contrast, pass `audit(records, required)` in [audit.py](audit.py) the complete metadata and a list of required variant names. Each dictionary must contain exactly these keys.

| Field | Meaning |
|---|---|
| `example` | Matched comparison ID, repeated across its variants |
| `variant` | One required condition, occurring once per example |
| `storm`, `surface`, `path` | The three source identifiers, fixed across the example |
| `parents` | List of additional protected provenance IDs shared across related captures |
| `fixed` | Prior commitment as `train`, `test` or `None` for no commitment |

Use stable identifiers from provenance. For example, two camera paths derived from the same original trajectory should carry the same path family if that family is the unit of exclusion. Use a common parent to group variants of one original capture that would otherwise be listed under different names. Aliases, omitted dependencies, missing entire examples or an incomplete list of required conditions cannot be inferred from the records. Compare them to a separately frozen inventory. The [quartet checks](../observability/Quartet.md) still need to validate event timing and registered sites.

Before inspecting scores, [reconcile the arrivals against the frozen plan](Inventory.md). Losing one whole comparison can conceal six source conflicts even when every surviving comparison contains all eight variants.

A prior commitment can represent previous use for fitting, tuning or calibration during development. When checking a final assignment, mark every example and require both sides to be nonempty. This checker treats development as one side. It does not validate a separate split for tuning within that side.

[Pahikkala et al.](https://arxiv.org/abs/1405.4423) distinguish predictions involving two previously unseen objects from predictions with partial prior exposure. Here the claim includes three source types and matched outcomes. The [earlier scalar forecast](../availability/Transfer.md) held out nights, with material phase excluded from its input. Reuse of phase across those folds does not invalidate that narrower task. This illustration does not reclassify any published comparison as independent transfer.

## Verification

Run `python -B split/test_audit.py`, `python -B split/audit.py`, `python -B split/figure.py` and `python -B split/test_report.py` at the repository root. The test enumerates assignments for all 255 nonempty subsets of a two by two by two grid, covering 1,012 cases with and without commitments. A separate method assigns the 12 factor identities directly for the three illustrated plans. It checks every one of 4,096 binary assignments per plan. Reordering the input or renaming identities preserved the decisions. Additional tests cover links through parents, impossible target counts and malformed records.

These counts establish feasibility only. Eight held-out examples from two storms do not provide eight independent storms. Report the number of source groups, predefine how uncertainty is assessed and check that enough independent groups remain for the intended inference. A [sign test illustration](Resolution.md) shows how the same record count can yield one, two or eight paired signs under different assumptions and source budgets.
