# Can a held label change its own defrost prediction?

The [metadata test](README.md) cannot detect undeclared inputs. Check one existing prediction path at runtime using invented records. Do not inspect a new experiment, alter the original implementation or score predictive accuracy.

## Design

Use the released [chronology forecaster](../chronology/predict.py) and its existing reader, encoder, fit, alternate solves and four-fold split. Construct exactly 512 pairs with paired weather permutations, two arrival states and two labels per branch, using NumPy seed 19028. Generate only the fields consumed by this interface. Point both file readers to an isolated temporary directory. Test one input adapter (step 2). Do not use measured labels or new weather groups.

Run the original predictions once. For each excluded fold in turn replace both post-arrival labels for its 128 nights with zeros, leaving both arrival readings, histories and every other label fixed. Require exact equality of the training features, training targets and query features passed to each prediction call for that fold. Check those arrays against a separate reconstruction from the invented source fields including the swapped-order control. Require the returned predictions of the excluded nights to agree within 10⁻¹⁰ absolute in all six outputs. Keep the internal alternate-solve checks active.

## Positive controls and limits

For each replacement require a change in training labels for every other fold, and at least one prediction change above 10⁻¹⁰ on another fold for each output. Check that query corruption and a held-label substitution in a training target are detected in copied inputs. Record failures before revising. This tests the specified perturbation on a synthetic fixture. It cannot prove absence of all leakage, verify the date of a weather forecast, or validate grouping beyond the checked path.
