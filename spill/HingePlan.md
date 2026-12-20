# Does a movable change of slope reverse the ranking?

## Design before computing the new scores

The [quadratic comparison](RankingResults.md) found the same ordering for every tested law on the full sample. It did not test whether an increasing response with one localized change of slope could reverse that ordering. We reuse the same inspected inputs. Publish this design before calculating the new extrema.

At each registered site use the continuous roughness law

    0.09 + m [A f + (B−A) max(f−t,0)].

Here f is frost, m is the fixed mask, and 0 ≤ t ≤ 1. The slopes A and B vary independently in [0.18,0.66]. Both slopes are strictly positive. At positive frost, dividing the bracket by f gives a weighted average of A and B, so the law respects the original scalar correction clamp. Fix all three parameters across predictors, schedules, histories and storm pairs. Sites may differ. This family and the earlier quadratic family overlap but neither contains the other.

The primary comparison uses all 164 pairs with continuous frost. Repeat with bytes and with pair 30 omitted only from scoring for both precisions. Use the two input reconstructions from [the preceding plan](RankingPlan.md), preserving every identity check and fold. No fitting or held-out evaluation. No threshold search on the actual network.

## Finite optimization over continuous parameters

Form the same signed four-cell difference X for m f. Let Y(t) be the difference for m max(f−t,0). Set k=B/A−1, with −8/11 ≤ k ≤ 8/3. The normalized change in mean squared drift is

    Q(k,t) = Δmean[(X+kY(t))²],

where Δ subtracts the lower-weight predictor from the higher-weight predictor. With different site laws the pooled unnormalized change averages A²Q over sites. A negative value repeated at every site witnesses a reversal. Positivity everywhere proves an increase for every permitted set of site laws.

Split [0,1] at every distinct input of either arm, retaining zero, one and tied events. Within each interval [l,h], Y(t)=C−tD. Substitute v=k t. The objective is now quadratic in (k,v) over two closed triangles. Each has vertices (0,0), (K,K l), (K,K h), with K either endpoint of the k range. Evaluate every vertex, each stationary point on an edge and every isolated interior stationary point. A singular Hessian requires no additional candidate because a stationary line reaches the boundary. Constant edges attain their values at both ends. Use exact rational arithmetic after converting the binary inputs. Break ties by smaller k, then smaller t, with t=0 for k=0. For witnesses set A=0.66 when k<0 and 0.18 otherwise.

Report the number of intervals, both normalized extrema, attaining parameters, threshold, RMS values of both predictors and signed RMS difference under each witness. Use the same six sign classifications and sensitivity rule as before. Also classify the restricted families k ≤ 0 and k ≥ 0 separately, including ties. A positive minimum in the primary comparison is required to claim the full-sample increase survives every single change of slope in this family. A nonpositive minimum refutes strict increase. A different sign classification on the second arithmetic path blocks a robust interpretation.

## Independent checks

Verify t=0, t=1 and k=0 against the exact constant-slope objective from the quadratic study. Compare direct four-cell roughness replay with both endpoint and interior witnesses, and check the two precision paths at those same parameter values. Require exact agreement within a rational reconstruction and differences no greater than 10⁻¹² between numerical paths for direct witness RMS. Audit any event sweep by separately reconstructing the polynomial on every interval from active sets or independent cumulative sums. Check all tied thresholds together, both triangle signs, no-change cases, singular and interior optima and the excluded row. Cross-check the triangle solver with a separate minimization or enclosure on synthetic quadratics. Stop interpretation on any failed identity. Do not generalize to multiple slope changes, normals, perceptual judgments or unobserved storms.
