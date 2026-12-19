# Can the records distinguish physical contact from storage loss?

## Scope

An [earlier replay](../restart/Plan.md) prescribed the deposit. Here the question is whether a record is eligible to evaluate an action at all. Use invented, synchronized single-site observations only. No images, actual contacts, simulator labels, training, fit or external calibration. Commit this fixture design before computing outcomes.

## Required histories

Cross commanded hit and miss with ample and pressured storage. Each branch covers integer seconds 0 through 12 unless the common monitoring window ends earlier. Check exact clock order, unique samples, finite fields, one object, event, site and surface identity, and equal build, initial fields, forcing, other actions and units. The contact command may differ between hit and miss. Storage policy is the only permitted change within a command. Do not infer identity from nearest position. Never treat missing samples as zero.

Use a common last second from 4 through 12 inclusive. Require collision flags at both seconds 2 and 3 of a hit, pressure strictly above 1 in synthetic units and absolute separation at most 0.01 mm inclusive. Every other sample must have no collision, zero pressure and clearance strictly above 0.1 mm. Require witnesses independent of both the trace record and the response. Check the same witness under both storage policies. Bracket sampled contact release by seconds 3 and 4. Sampling cannot exclude a brief intervening separation. Encode distances and measured levels as integer micrometres so the 10 and 100 micrometre boundaries are exact.

A hit creates a trace at second 2. Misses create no contact trace. Both policies start empty. One unrelated dummy record arrives at second 6 and remains. It has no physical effect. The ample capacity is two records. The limited capacity is one and keeps the newest record. Observe after all events at each timestamp. Occupancy equals the number of surviving records. Only the limited hit should report a capacity eviction, exactly at second 6, without a contact trace thereafter. Require the independent physical measurement even after deletion. If monitoring stops before 6, report incomplete storage evidence. Do not extrapolate.

## Decision

Use hit minus miss in millimetres at each shared second. Require that baseline responses agree with zero through second 1. Use 0.01 mm as an illustrative resolution. On the ample branch bracket final observed loss between the last resolved sample and the first following unresolved sample only if at least three consecutive unresolved samples remain through the end. Reset after a rebound. Otherwise report right censoring at the last observation, or never resolved if applicable. Report observed follow-up duration. Do not infer permanent clearing beyond the observed window.

Treat magnitude strictly above 10 micrometres as resolved. Require identical initial levels across all four branches, exact zero baseline response, and exact agreement between policies through second 5 when available. Earlier divergence invalidates attribution. Report follow-up from the first unresolved sample of a confirmed final run to the end. Three samples at one-second spacing cover two seconds. Also report the last monitored time in censored cases.

For each second from 6 onward, retain signed limited minus ample errors in both branch levels and in the hit-minus-miss response. Flag loss when ample alone is resolved and a stale effect when limited alone is resolved. Flag a sign reversal for two resolved opposite signs. Separately flag absolute response magnitude changes above 10 micrometres. Count any nonzero branch discrepancies even when the response cancels exactly. Do not infer physical clearing from deletion or from a single small reading.

## Checks

Use a background level of 1 mm. The ordinary hit adds 0.08 mm from 2 through 8, zero otherwise. In separate controls remove the limited effect from 6, retain it through 10, add 0.04 mm to both limited branches from 6, reverse or halve the limited effect from 6, and vary the response in both policies together. Include a final return after apparent clearing. Exhaustively compare a forward release calculation and an independent reverse scan on every binary resolution pattern from second 2 through each allowed last second.

Include preservation through eviction, premature loss, delayed loss, shared offsets, no initial effect, a rebound, insufficient follow-up, invalid witness, mismatched history, stale identity, malformed times, missing field, inconsistent occupancy and wrong reason. Verify thresholds including equality and the last-resolved bracket with an independent backward scan. Report every outcome, retaining failures. This is a test of evidence requirements. No engine, measured instrument precision or transfer to new surfaces is implied.
