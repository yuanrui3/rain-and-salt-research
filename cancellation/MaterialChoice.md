# Identical endpoint scores can give opposite conclusions about an action

Suppose two simulations use the same weather forecast and the same two materials equally often. One simulation keeps the material choice fixed across all four branches of a comparison. The other makes a fresh choice on each branch. Every endpoint has the same distribution under the two rules. The expected error in the effect of an action can still change sign relative to a common baseline.

In this synthetic comparison, **six of eight normal scores improved with one shared choice. None improved with four independent choices.** Every average endpoint score stayed fixed in expectation. The distinction matters when comparing possible outcomes of the same event. Matching the accuracy of each outcome separately does not fix how their errors combine.

## What the comparison holds fixed

We reuse the [forecast and material study](README.md). A night supplies two weather histories and two actions per history. The action effect is the change from parking to 180 seconds of idling with automatic defrost. The interaction is the wet-first action effect minus the cold-first action effect. For normals we subtract vectors without renormalizing the interaction.

At each forecast endpoint choose between the analytic material and one fitted alternative with probability one half each. The reference always uses the analytic material on the corresponding replay states. The baseline uses the analytic material on the predicted states. We score the squared length of the interaction error before averaging over material choices, the same 64 locations and 512 synthetic training nights. The two-second and ten-second replays are scored separately with their own labels. WeatherFlag has weather and order. Combined also has a four-bit frost reading at arrival.

The table shows the expected change from baseline in mean squared normal interaction error, multiplied by one million. Negative means improvement. Each of the middle two rules makes two independent draws, sharing a choice either across both actions in one weather order or across both orders for one action.

| Step | Forecast | Alternative | Shared | By order | By action | Independent |
|---|---|---|---:|---:|---:|---:|
| 2 s | WeatherFlag | Table | −0.253 | −0.199 | −0.148 | +0.661 |
| 2 s | WeatherFlag | Neural | −0.951 | −0.841 | −0.776 | +0.425 |
| 2 s | Combined | Table | −0.142 | −0.070 | −0.036 | +0.857 |
| 2 s | Combined | Neural | +0.068 | +0.181 | +0.230 | +1.545 |
| 10 s | WeatherFlag | Table | −0.330 | −0.269 | −0.235 | +0.564 |
| 10 s | WeatherFlag | Neural | −1.054 | −0.931 | −0.892 | +0.291 |
| 10 s | Combined | Table | −0.191 | −0.104 | −0.093 | +0.789 |
| 10 s | Combined | Neural | +0.007 | +0.138 | +0.160 | +1.456 |

Sharing by either order or action retained all eight directions here. Roughness gave a different result. Even the best common joint distribution with these fair marginals increased squared roughness error in all eight conditions. The [complete results](material-choice.txt) include both channels, the attainable extrema and an algebraic midpoint control.

## Why the scores separate

Index the branches as wet parked, wet idle, cold parked and cold idle. Let S be the baseline interaction error at one site. Multiply each fitted-minus-analytic endpoint difference at the forecast by its interaction sign (−, +, +, −), giving four vectors dᵢ. If Bᵢ indicates a fitted endpoint, the total interaction error is

    S + Σ Bᵢ dᵢ.

Every fair rule has mean error vector M = S + ½ Σ dᵢ. Its expected squared error equals ‖M‖² plus the mean squared departure from M. For independent fair draws shared within groups G, this becomes

    ‖M‖² + ¼ Σ_G ‖Σ_{i in G} dᵢ‖².

The mean vector is the same, but the second term depends on which residuals meet before squaring. With one draw for all four branches, the expected score change is exactly half the [previously reported](results.txt) change from always using the fitted material. The arithmetic midpoint has no choice variance. It improves the normal score in all eight conditions, even in the two where every fair random choice makes it worse. This midpoint is an average of interaction predictions. It need not arise from four unit normals produced by either renderer. A [separate test](Unit.md) normalizes the blend at each endpoint before subtraction. It changes the endpoint distribution.

## Sharp limits from eight pairs

A binary assignment and its complement produce opposite departures from M. Each pair therefore has the same squared departure, and a fair draw between its two assignments satisfies all four marginal constraints. For any distribution with fair marginals, the linear cross term with M averages to zero. The remaining variance is a weighted average of the eight pair values. This proves that their minimum and maximum are attainable bounds, even for a distribution that assigns unequal probabilities to complementary assignments.

We require one joint distribution for all nights and locations within a reported condition. The extrema are taken after averaging their scores. An adaptive choice based on each site would answer a different question.

Across all 16 rows the pair 0000/1111 minimized error, and 0110/1001 maximized it. The latter groups endpoints by interaction sign. For example, on two-second WeatherFlag neural normals the range was −0.951 to +3.982 in the table's units. This ordering is specific to these residuals. In a scalar control, take the forecast and target outputs to be (1,0,0,1) and the alternative (0,1,1,0). The shared rule gives squared interaction error 8. The sign-grouped rule gives 4, reversing the ranking.

## Scope

This retrospective diagnostic uses the same training cases and a designed material family. It enumerates assignments exactly. No new forecast, training split or random simulation was introduced. The choices illustrate how correlation affects a score. They do not model a measured rendering policy. A negative difference does not demonstrate greater physical accuracy, a visible improvement or reduced flicker.

The [calculation](material_choice.py) enumerates all 16 assignments and checks endpoint invariance and the group formula. The [independent reduction](check_material_choice.py) uses pairwise products of endpoint errors and verifies all 112 reported scalar values plus both extremizers per row. Both share the published forecasts and calibration functions. The [small controls](test_material_choice.py) check polarity, a non-collinear example, a fair distribution with no complementary pair in its support, invalid probabilities and the reversed ranking.

## Reproduction

The original endpoint comparison was known before the switching rules were evaluated. We fixed the four rules and the fair-marginal bounds before computing their scores. This diagnostic uses the original fitted models and the same training cases throughout.

From the repository root run the following with NumPy and assertions enabled.

    python -B cancellation/material_choice.py
    python -B cancellation/test_material_choice.py
    python -B cancellation/check_material_choice.py
    python -B cancellation/check_material_text.py
