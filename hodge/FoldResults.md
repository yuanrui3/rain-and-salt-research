# Storing differences saved bytes on four visits

**The paired format used 1,571 bytes, compared with 1,645 for independent support coding and 1,654 for DEFLATE.** The primary test passed. The simpler three-mode format tied it on every selected visit.

This test covers a stamp on one synthetic drying film, with two complete maps of 221 shading normals per visit. One map shows the stamped surface and the other shows how the same surface evolved without the stamp. We first used the [existing quantizer](PairResults.md). We then compared ways to store its 476 bytes. Each had to recover the entire record exactly. None restores detail already lost to quantization.

## Which comparison counts?

The [protocol](FoldPlan.md) selected Linear coordinates on the analytic material, the Split transform and outgoing edges. It specified the visits at 3, 7, 8 and 10 seconds. At those times the earlier comparison found differences between the two geometric decoders. We counted one four-byte offset per pair and treated each visit as independently readable.

![Indexed bytes by time and storage method. The four shaded visits determine the decision.](fold.svg)

Across the four visits the paired format saved 74 bytes against independent coding and 83 against DEFLATE. It beat both methods on all four visits. The fixed indexed records took 1,920 bytes.

| Time | Independent | Three | Four | DEFLATE | Three modes | Four modes |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 215 | 216 | 216 | 228 | 0000 | 0000 |
| 3 | 402 | 390 | 390 | 408 | 1100 | 1100 |
| 7 | 409 | 397 | 397 | 413 | 1100 | 1100 |
| 8 | 409 | 397 | 397 | 413 | 1100 | 1100 |
| 10 | 425 | 387 | 387 | 420 | 1100 | 1100 |
| 12 | 430 | 238 | 238 | 239 | 1100 | 1100 |
| 13 | 432 | 239 | 239 | 240 | 1100 | 1100 |
| 14 | 44 | 45 | 45 | 27 | 0000 | 0000 |
| 16 | 44 | 45 | 45 | 27 | 0000 | 0000 |

Each digit identifies a transform selected for a corresponding pair of blocks. Mode 0 leaves the coefficients separate. Modes 1 and 2 keep the first and store either a difference or a sum. Mode 3 stores both the sum and the difference. All arithmetic on the signed digits wraps modulo 15. Doubling a digit can be undone by multiplying by eight, so the two original digits remain recoverable. Peaks are copied verbatim, even if equal. The four choices share a one-byte tag. Independent coding uses mode 0 throughout and has no tag. All systems fall back to verbatim storage at 476 bytes or more before indexing.

All four visits used a difference for the two large blocks and independent coding for both borders. Mode 3 provided no additional saving here. The other visits show why the choice of times matters. At twelve seconds paired coding beat independent coding by 192 bytes but beat DEFLATE by just one byte. At fourteen and sixteen seconds the paired format lost to both alternatives.

## Totals across the original cases

“Four” in a group label denotes the four selected times and “five” denotes the remaining visits. Each combines both assignments and three materials. The five representations are alternatives. Adding their byte counts is a check on the experiment, with no direct interpretation as a shipped archive. The Primary row is already included in the group totals. Fixed omits the index. Indexed adds it. Every other column includes it.

| Group | N | Fixed | Indexed | Independent | Three | Four | DEFLATE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Primary | 4 | 1904 | 1920 | 1645 | 1571 | 1571 | 1654 |
| Direct Separate four | 24 | 11424 | 11520 | 7256 | 7005 | 7005 | 7720 |
| Direct Separate five | 30 | 14280 | 14400 | 3780 | 2942 | 2942 | 2886 |
| Direct Coupled four | 24 | 11424 | 11520 | 6647 | 6615 | 6615 | 7481 |
| Direct Coupled five | 30 | 14280 | 14400 | 3636 | 2942 | 2942 | 2898 |
| Direct Chart four | 24 | 11424 | 11520 | 7257 | 7008 | 7008 | 7732 |
| Direct Chart five | 30 | 14280 | 14400 | 3780 | 2942 | 2942 | 2885 |
| Direct Linear four | 24 | 11424 | 11520 | 6660 | 6632 | 6632 | 7495 |
| Direct Linear five | 30 | 14280 | 14400 | 3636 | 2942 | 2942 | 2896 |
| Direct Arc four | 24 | 11424 | 11520 | 6660 | 6632 | 6632 | 7500 |
| Direct Arc five | 30 | 14280 | 14400 | 3636 | 2942 | 2942 | 2896 |
| Cosine Separate four | 24 | 11424 | 11520 | 9302 | 9112 | 9112 | 8519 |
| Cosine Separate five | 30 | 14280 | 14400 | 5432 | 4514 | 4514 | 4285 |
| Cosine Coupled four | 24 | 11424 | 11520 | 9210 | 8713 | 8713 | 8909 |
| Cosine Coupled five | 30 | 14280 | 14400 | 6700 | 4514 | 4514 | 4275 |
| Cosine Chart four | 24 | 11424 | 11520 | 9300 | 9109 | 9109 | 8496 |
| Cosine Chart five | 30 | 14280 | 14400 | 5428 | 4512 | 4512 | 4292 |
| Cosine Linear four | 24 | 11424 | 11520 | 9208 | 8717 | 8717 | 8884 |
| Cosine Linear five | 30 | 14280 | 14400 | 6698 | 4512 | 4512 | 4275 |
| Cosine Arc four | 24 | 11424 | 11520 | 9208 | 8717 | 8717 | 8877 |
| Cosine Arc five | 30 | 14280 | 14400 | 6698 | 4512 | 4512 | 4275 |
| Split Separate four | 24 | 11424 | 11520 | 9566 | 9397 | 9397 | 9169 |
| Split Separate five | 30 | 14280 | 14400 | 5620 | 4655 | 4655 | 4498 |
| Split Coupled four | 24 | 11424 | 11520 | 9658 | 9176 | 9176 | 9610 |
| Split Coupled five | 30 | 14280 | 14400 | 6935 | 4655 | 4655 | 4482 |
| Split Chart four | 24 | 11424 | 11520 | 9568 | 9399 | 9399 | 9157 |
| Split Chart five | 30 | 14280 | 14400 | 5621 | 4656 | 4656 | 4503 |
| Split Linear four | 24 | 11424 | 11520 | 9658 | 9185 | 9185 | 9604 |
| Split Linear five | 30 | 14280 | 14400 | 6937 | 4656 | 4656 | 4491 |
| Split Arc four | 24 | 11424 | 11520 | 9658 | 9185 | 9185 | 9608 |
| Split Arc five | 30 | 14280 | 14400 | 6937 | 4656 | 4656 | 4491 |
| All | 810 | 385560 | 388800 | 210290 | 185154 | 185154 | 187089 |

## Savings and per-record comparisons

Each Δ is the comparison method’s bytes minus four-mode bytes. A positive number means the four-mode stream was smaller. Counts list wins, ties and losses for four modes against each alternative in that order. An improvement over independent storage does not by itself establish a benefit for mode 3.

| Group | Δ independent | Δ three | Δ DEFLATE | vs independent | vs three | vs DEFLATE |
| --- | --- | --- | --- | --- | --- | --- |
| Primary | 74 | 0 | 83 | 4/0/0 | 0/4/0 | 4/0/0 |
| Direct Separate four | 251 | 0 | 715 | 21/0/3 | 0/24/0 | 24/0/0 |
| Direct Separate five | 838 | 0 | -56 | 6/0/24 | 0/30/0 | 18/0/12 |
| Direct Coupled four | 32 | 0 | 866 | 6/0/18 | 0/24/0 | 24/0/0 |
| Direct Coupled five | 694 | 0 | -44 | 12/0/18 | 0/30/0 | 12/0/18 |
| Direct Chart four | 249 | 0 | 724 | 21/0/3 | 0/24/0 | 24/0/0 |
| Direct Chart five | 838 | 0 | -57 | 6/0/24 | 0/30/0 | 18/0/12 |
| Direct Linear four | 28 | 0 | 863 | 6/0/18 | 0/24/0 | 24/0/0 |
| Direct Linear five | 694 | 0 | -46 | 12/0/18 | 0/30/0 | 12/0/18 |
| Direct Arc four | 28 | 0 | 868 | 6/0/18 | 0/24/0 | 24/0/0 |
| Direct Arc five | 694 | 0 | -46 | 12/0/18 | 0/30/0 | 12/0/18 |
| Cosine Separate four | 190 | 0 | -593 | 24/0/0 | 0/24/0 | 0/0/24 |
| Cosine Separate five | 918 | 0 | -229 | 6/0/24 | 0/30/0 | 8/0/22 |
| Cosine Coupled four | 497 | 0 | 196 | 24/0/0 | 0/24/0 | 20/4/0 |
| Cosine Coupled five | 2186 | 0 | -239 | 12/0/18 | 0/30/0 | 8/0/22 |
| Cosine Chart four | 191 | 0 | -613 | 24/0/0 | 0/24/0 | 0/0/24 |
| Cosine Chart five | 916 | 0 | -220 | 6/0/24 | 0/30/0 | 10/1/19 |
| Cosine Linear four | 491 | 0 | 167 | 24/0/0 | 0/24/0 | 16/2/6 |
| Cosine Linear five | 2186 | 0 | -237 | 12/0/18 | 0/30/0 | 6/2/22 |
| Cosine Arc four | 491 | 0 | 160 | 24/0/0 | 0/24/0 | 14/4/6 |
| Cosine Arc five | 2186 | 0 | -237 | 12/0/18 | 0/30/0 | 6/2/22 |
| Split Separate four | 169 | 0 | -228 | 21/0/3 | 0/24/0 | 3/0/21 |
| Split Separate five | 965 | 0 | -157 | 6/0/24 | 0/30/0 | 14/0/16 |
| Split Coupled four | 482 | 0 | 434 | 24/0/0 | 0/24/0 | 24/0/0 |
| Split Coupled five | 2280 | 0 | -173 | 12/0/18 | 0/30/0 | 12/0/18 |
| Split Chart four | 169 | 0 | -242 | 21/0/3 | 0/24/0 | 2/0/22 |
| Split Chart five | 965 | 0 | -153 | 6/0/24 | 0/30/0 | 14/1/15 |
| Split Linear four | 473 | 0 | 419 | 24/0/0 | 0/24/0 | 24/0/0 |
| Split Linear five | 2281 | 0 | -165 | 12/0/18 | 0/30/0 | 13/0/17 |
| Split Arc four | 473 | 0 | 423 | 24/0/0 | 0/24/0 | 24/0/0 |
| Split Arc five | 2281 | 0 | -165 | 12/0/18 | 0/30/0 | 13/0/17 |
| All | 25136 | 0 | 1935 | 438/0/372 | 0/810/0 | 423/16/371 |

## Selected modes

The columns count uses of modes in numerical order, excluding raw fallback records. The two raw columns count whole records, each containing four block pairs. No per-block choices are sent with these records.

| Group | Three modes | Three raw | Four modes | Four raw |
| --- | --- | --- | --- | --- |
| Primary | 8/8/0 | 0 | 8/8/0/0 | 0 |
| Direct Separate four | 41/55/0 | 0 | 41/55/0/0 | 0 |
| Direct Separate five | 99/21/0 | 0 | 99/21/0/0 | 0 |
| Direct Coupled four | 84/12/0 | 0 | 84/12/0/0 | 0 |
| Direct Coupled five | 96/24/0 | 0 | 96/24/0/0 | 0 |
| Direct Chart four | 41/55/0 | 0 | 41/55/0/0 | 0 |
| Direct Chart five | 99/21/0 | 0 | 99/21/0/0 | 0 |
| Direct Linear four | 84/12/0 | 0 | 84/12/0/0 | 0 |
| Direct Linear five | 96/24/0 | 0 | 96/24/0/0 | 0 |
| Direct Arc four | 84/12/0 | 0 | 84/12/0/0 | 0 |
| Direct Arc five | 96/24/0 | 0 | 96/24/0/0 | 0 |
| Cosine Separate four | 51/45/0 | 0 | 51/45/0/0 | 0 |
| Cosine Separate five | 99/21/0 | 0 | 99/21/0/0 | 0 |
| Cosine Coupled four | 48/48/0 | 0 | 48/48/0/0 | 0 |
| Cosine Coupled five | 96/24/0 | 0 | 96/24/0/0 | 0 |
| Cosine Chart four | 51/45/0 | 0 | 51/45/0/0 | 0 |
| Cosine Chart five | 99/21/0 | 0 | 99/21/0/0 | 0 |
| Cosine Linear four | 48/48/0 | 0 | 48/48/0/0 | 0 |
| Cosine Linear five | 96/24/0 | 0 | 96/24/0/0 | 0 |
| Cosine Arc four | 48/48/0 | 0 | 48/48/0/0 | 0 |
| Cosine Arc five | 96/24/0 | 0 | 96/24/0/0 | 0 |
| Split Separate four | 57/39/0 | 0 | 57/39/0/0 | 0 |
| Split Separate five | 99/21/0 | 0 | 99/21/0/0 | 0 |
| Split Coupled four | 48/48/0 | 0 | 48/48/0/0 | 0 |
| Split Coupled five | 96/24/0 | 0 | 96/24/0/0 | 0 |
| Split Chart four | 57/39/0 | 0 | 57/39/0/0 | 0 |
| Split Chart five | 99/21/0 | 0 | 99/21/0/0 | 0 |
| Split Linear four | 48/48/0 | 0 | 48/48/0/0 | 0 |
| Split Linear five | 96/24/0 | 0 | 96/24/0/0 | 0 |
| Split Arc four | 48/48/0 | 0 | 48/48/0/0 | 0 |
| Split Arc five | 96/24/0 | 0 | 96/24/0/0 | 0 |
| All | 2296/944/0 | 0 | 2296/944/0/0 | 0 |

## Reproduction and limits

See [all records](fold.txt), [original compressor streams](fold_candidates.txt), [independent length checks](fold_check.py) and the [independent decoder](fold_replay.py). The first line of the compressed archive names the build and runtime zlib versions. Retain those streams for comparison when a different version gives different output.

```sh
python -B hodge/fold_archive.py verify | cmp - hodge/fold.txt
python -B hodge/fold_replay.py
python -B hodge/fold_figure.py | cmp - hodge/fold.svg
python -B hodge/test_fold_report.py
```

Comparisons exclude the shared decoder, material identity, roughness, camera and trajectory. Nothing here measures runtime speed, GPU memory, installed game size or how often these patterns occur on other surfaces.
