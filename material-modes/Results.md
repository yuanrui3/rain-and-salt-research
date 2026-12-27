# Can endpoint accuracy miss an error in the change?

**Normals on all quadruples.** The table had smaller endpoint error. The network had smaller error in the change of contrasts.

The [design](Plan.md) holds the code tuples, site weights and squared Euclidean metric fixed. Only the response changes. We already knew the drift rankings. This is an accounting of errors on a finite synthetic grid.

The endpoint score averages the four squared errors. Contrast scores the signed difference between histories under each schedule. Drift scores the change of that difference across schedules. All three compare against the same analytic target. Each includes all 16 sites. Normal errors use the three vector components together.

The two case sets overlap. The one-code subset selects a schedule shift of exactly one code in either direction. All values use original squared units. Negative differences favor the table. A difference within 10⁻¹⁴ counts as a tie.

## All quadruples (6,906,894)

### Normal

| Method | Endpoint | Contrast | Drift |
|---|---:|---:|---:|
| Network | 6.8415911e-07 | 5.2691219e-07 | 2.9100402e-07 |
| Table | 5.6458631e-07 | 3.9284451e-07 | 3.5365811e-07 |
| Table minus network | -1.1957279e-07 | -1.3406768e-07 | 6.2654097e-08 |

| Method | Level | History | Schedule | Interaction |
|---|---:|---:|---:|---:|
| Network | 4.3889076e-07 | 1.1354030e-07 | 1.1354030e-07 | 1.8187751e-08 |
| Table | 3.9026769e-07 | 7.6107497e-08 | 7.6107497e-08 | 2.2103632e-08 |
| Table minus network | -4.8623075e-08 | -3.7432801e-08 | -3.7432801e-08 | 3.9158811e-09 |

The table wins on endpoints and the network wins on drift.

### Roughness

| Method | Endpoint | Contrast | Drift |
|---|---:|---:|---:|
| Network | 2.6107764e-07 | 1.9331726e-07 | 1.3850451e-07 |
| Table | 8.3807371e-09 | 5.3833474e-09 | 4.9246078e-09 |
| Table minus network | -2.5269691e-07 | -1.8793391e-07 | -1.3357990e-07 |

| Method | Level | History | Schedule | Interaction |
|---|---:|---:|---:|---:|
| Network | 1.7307555e-07 | 3.9672783e-08 | 3.9672783e-08 | 8.6565317e-09 |
| Table | 5.9968514e-09 | 1.0380489e-09 | 1.0380489e-09 | 3.0778799e-10 |
| Table minus network | -1.6707870e-07 | -3.8634734e-08 | -3.8634734e-08 | -8.3487438e-09 |

The table wins on both measures.

## One-code shifts (94,178)

### Normal

| Method | Endpoint | Contrast | Drift |
|---|---:|---:|---:|
| Network | 7.1773154e-07 | 7.7889392e-07 | 2.2014031e-10 |
| Table | 5.8371014e-07 | 5.5381162e-07 | 7.4246469e-10 |
| Table minus network | -1.3402139e-07 | -2.2508230e-07 | 5.2232438e-10 |

| Method | Level | History | Schedule | Interaction |
|---|---:|---:|---:|---:|
| Network | 5.2297915e-07 | 1.9470972e-07 | 2.8908586e-11 | 1.3758770e-11 |
| Table | 4.4519907e-07 | 1.3840650e-07 | 5.8170678e-11 | 4.6404043e-11 |
| Table minus network | -7.7780080e-08 | -5.6303221e-08 | 2.9262092e-11 | 3.2645274e-11 |

The table wins on endpoints and the network wins on drift.

### Roughness

| Method | Endpoint | Contrast | Drift |
|---|---:|---:|---:|
| Network | 2.7302097e-07 | 2.8071364e-07 | 1.1930399e-10 |
| Table | 8.5578698e-09 | 7.4344893e-09 | 2.2996309e-11 |
| Table minus network | -2.6446310e-07 | -2.7327915e-07 | -9.6307679e-11 |

| Method | Level | History | Schedule | Interaction |
|---|---:|---:|---:|---:|
| Network | 2.0282845e-07 | 7.0170952e-08 | 1.4107903e-11 | 7.4564992e-12 |
| Table | 6.6976803e-09 | 1.8571851e-09 | 1.5671670e-12 | 1.4372693e-12 |
| Table minus network | -1.9613077e-07 | -6.8313767e-08 | -1.2540736e-11 | -6.0192300e-12 |

The table wins on both measures.

## Reading the split

The four components sum to the endpoint score before rounding. Four times the sum of history and interaction gives the contrast score. Sixteen times interaction gives the drift score. In the full set, exchanging the history and schedule axes preserves the grid, so their energies agree. Restricting only the schedule shift can break that symmetry.

The [independent calculation](diagonal.py) groups ordered pairs by the sum of their codes. It enumerates both one-code directions directly and checks endpoint frequencies. The [saved rows](results.txt) retain the differences before display rounding.

Each method approximates a known target that can itself be evaluated. No result establishes performance on natural ice, a visible improvement or a frame-time saving.
