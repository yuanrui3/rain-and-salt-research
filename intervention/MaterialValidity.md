# A complete joint score can coexist with a broken material record

The [heater example](README.md) measures one joint contrast. A complete score means the checker obtained the entries it uses. It does not certify every supplied material value. We tested the distinction by changing one input at a time while keeping both thickness channels fixed.

## Reference inputs

With both materials present, the checker rejected all 126 nonfinite injections. With the opposite material missing, it accepted all 126. The reference calculation skips the pair of appearances when either is absent. Every accepted target list was identical to that of its missing-only control. In 18 cases the missing material was at the sole joint anchor, so no joint comparison remained. In the other 108 cases the original joint anchor remained eligible.

A [separate precheck](material_validity.py) calls the existing material validator on each supplied value before pairing. It flagged the corrupted side in all 252 trials. It leaves absent values for the existing missing-data rules. It does not recover missing observations.

## Candidate inputs

Of 144 nonfinite injections, the 18 at the joint point withheld the visual mean and identified the missing point. The other 108 visible and 18 hidden injections left the joint mean at zero. These are errors for the one unchanged joint contrast. The malformed values contributed no terms. A separate scan identified all 144 bad records. [Removing an entire endpoint](GroupWeight.md) triggers a different completeness check. The all-anchor state error remained zero in every case.

The 16 missing-material controls include two unchanged absent entries. Only the two omissions at the joint point withheld the visual mean. For a downstream use that requires all supplied materials to be valid, check them separately and report the failure alongside score availability.

## Reproduction

Each nonfinite series uses three fields, three values and two branches per anchor. In reference rows the penultimate column counts joint anchors in the corresponding uncorrupted control, including the specified omission. In candidate rows it gives the original score's completeness flag. The last column counts trials.

```
candidate hidden invalid True 18
candidate hidden missing True 2
candidate joint invalid False 18
candidate joint missing False 2
candidate other visible invalid True 108
candidate other visible missing True 12
reference both present rejected 1 126
reference other missing accepted 0 18
reference other missing accepted 1 108
```

Run `python -B intervention/test_material_validity.py`. The [design](MaterialValidityPlan.md) uses invented inputs and a fixed selection rule. The original evaluator and its results remain unchanged. These counts give no estimate of how often data fail in an engine.
