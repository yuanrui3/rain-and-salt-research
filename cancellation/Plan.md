# Can an inaccurate material conceal a forecast error?

## Question and scope

After the [input controls](../chronology/README.md), we know the neural material's aggregate interaction errors. The [earlier comparison](../interaction/README.md) also evaluated a table with replayed inputs. Neither isolates cancellation between signed state and material errors at the forecast input. This is an exploratory diagnostic restricted to the same 512 training nights. Freeze the design before computing any new component scores.

## Fixed predictions and contrasts

Use WeatherFlag and Combined from the matched input controls. Retain the existing whole-night exclusions, both numerical replays (2 s and 10 s), endpoints, clipping, analytic target, frozen neural model, table construction and 64 registered locations per night. At each step use that step's own labels. Do not pool the replays. Rebuild the table only from its original calibration design. Do not fit any new predictors or inspect any other nights.

Write C(M,z) for the wet-first minus cold-first contrast of the 180-second idling-with-defrost minus parked response under material M at endpoint states z. Take the interaction after evaluating all four endpoints. Let A be the analytic material, M the fitted table or the network, y the replay and p the forecast. At a fixed point define

    S = C(A,p) − C(A,y)
    R = C(M,p) − C(A,p)
    T = C(M,p) − C(A,y) = S + R

This is a particular decomposition through the analytic material at the predicted state. R includes any dependence of the approximation error on the predicted states. Avoid a causal interpretation. Evaluate roughness and three-component tangent-space normals separately. Do not normalize interaction vectors.

## Measurements and decisions

For each step, predictor, material and channel, average first over locations then over nights with equal weights. Report mean lengths of S, R and T, and separately report mean squared lengths, the signed cross term 2 mean(S · R) and the change in mean squared error from S to T. For roughness use absolute values and scalar products. Vector squared length is the sum across components. Do not compare units across channels.

A negative cross term means some average cancellation. A stricter finding is a total mean squared error below that of the analytic material at the same predicted states. That requires the cross term to outweigh the mean squared length of R. Record both decisions independently with a 1e-12 absolute dead band. Also count nights on which T has lower, tied or higher mean squared error than S using the same tolerance. Report whether the fitted materials change rank between residual and total mean squared error in each condition. Do not infer better material fidelity from lower total error.

## Verification

Check vector closure and the squared identity per location and in aggregate at absolute tolerance 1e-12. Verify the cross term independently by polarization using S + R and S − R. Include constructed cases for full cancellation, orthogonality, reinforcement, negative cross term with overcorrection, and zero residual. Recover the published mean neural interaction distances for both forecasts at both steps to 1e-9. Independently verify predicted-state analytic and fitted outputs using the existing alternate evaluations or scalar checks. Stop interpretation on any mismatch. Report every cell, including ties, with no additional model selection or generalization claim.
