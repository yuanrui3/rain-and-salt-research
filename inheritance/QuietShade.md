# One late frost byte reaches the neural material

At hour 50 of a constant freeze the fixed neural material gave different roughness and normal vectors at **all 16 sites**. The preceding 100 readings agreed, including the initial state. Both channels agreed again half an hour later. The underlying rime values had been different all along.

We deliberately [selected](QuietShadePlan.md) the longest matching example in the [binary64 enumeration](QuietLimit.md). Both cells had full coverage. Only at step 100 did one cell use frost code 109 while the other still used 108. The table reports steps above a distance of 10⁻¹², then the site count and root mean square distance at step 100. Roughness uses absolute distance and normals use Euclidean chord length.

```
rough steps 100
at 100 16 0.00190900944
normal steps 100
at 100 16 0.00025032435
```

Run `python -B inheritance/test_quiet_shade.py`. We checked the batched result by evaluating the same network one site at a time with reversed codes and equal-code controls. This verifies the path from stored history to material parameters. The 16 sites share one forcing and model. These differences do not establish that anyone could see a change, or that such a delay occurs in ordinary weather. With bounded goals, an [exact test](QuietRange.md) decides whether a later split is possible.
