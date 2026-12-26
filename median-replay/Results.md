# One restored heat on the sampled display partition

The [protocol](Plan.md) restores one exact rational midpoint per saved interval. The partition has 2,218 records, 8,868 shared bytes and two bytes per saved cell. No representative table is required. The [controls](../return-risk/Results.md) reuse the same interval boundaries except Fine heat, which restores one heat from a finer partition of 30,723 records. Free is the uncapped mean with unit length retained for normals.

Each peak covers all initial heats. RMS averages squared error before taking the root. All pools three equally weighted forecasts.

## Normal chord

| Air (°C) | Decoder | Peak | RMS |
| --- | --- | --- | --- |
| -2 | Median heat | 0.000501833119 | 0.000004242819 |
| -2 | Equal blend | 0.000250916562 | 0.000004231120 |
| -2 | Four bits | 0.000262216746 | 0.000003590237 |
| -2 | Fine heat | 0.000501833119 | 0.000001063556 |
| -2 | Free | 0.000500542318 | 0.000003459317 |
| -3 | Median heat | 0.000509919247 | 0.000007807251 |
| -3 | Equal blend | 0.000254959625 | 0.000007923466 |
| -3 | Four bits | 0.000262216746 | 0.000006788205 |
| -3 | Fine heat | 0.000509919247 | 0.000002042687 |
| -3 | Free | 0.000507195465 | 0.000006355496 |
| -4 | Median heat | 0.000524433487 | 0.000009651209 |
| -4 | Equal blend | 0.000262216746 | 0.000010372558 |
| -4 | Four bits | 0.000262216746 | 0.000008819595 |
| -4 | Fine heat | 0.000524433487 | 0.000002769739 |
| -4 | Free | 0.000518706893 | 0.000007930518 |
| All | Median heat | 0.000524433487 | 0.000007574090 |
| All | Equal blend | 0.000262216746 | 0.000007921987 |
| All | Four bits | 0.000262216746 | 0.000006751661 |
| All | Fine heat | 0.000524433487 | 0.000002079678 |
| All | Free | 0.000518706893 | 0.000006198180 |

| Control | Median pooled RMS lower by more than 10⁻¹² |
| --- | --- |
| Equal blend | yes |
| Four bits | no |
| Fine heat | no |

## Roughness

| Air (°C) | Decoder | Peak | RMS |
| --- | --- | --- | --- |
| -2 | Median heat | 0.002094920533 | 0.000024005574 |
| -2 | Equal blend | 0.001047460266 | 0.000023942726 |
| -2 | Four bits | 0.001075463782 | 0.000020224812 |
| -2 | Fine heat | 0.002094920533 | 0.000006012990 |
| -2 | Free | 0.002075862168 | 0.000019572446 |
| -3 | Median heat | 0.002148342493 | 0.000045190965 |
| -3 | Equal blend | 0.001074171247 | 0.000045801953 |
| -3 | Four bits | 0.001075463782 | 0.000039542949 |
| -3 | Fine heat | 0.002148342493 | 0.000011771164 |
| -3 | Free | 0.002145093436 | 0.000036780747 |
| -4 | Median heat | 0.002150927563 | 0.000056145068 |
| -4 | Equal blend | 0.001075463782 | 0.000060264826 |
| -4 | Four bits | 0.001075463782 | 0.000051857619 |
| -4 | Fine heat | 0.002150927563 | 0.000016099584 |
| -4 | Free | 0.002147279952 | 0.000046134820 |
| All | Median heat | 0.002150927563 | 0.000043858711 |
| All | Equal blend | 0.001075463782 | 0.000045836384 |
| All | Four bits | 0.001075463782 | 0.000039420386 |
| All | Fine heat | 0.002150927563 | 0.000012026539 |
| All | Free | 0.002147279952 | 0.000035890229 |

| Control | Median pooled RMS lower by more than 10⁻¹² |
| --- | --- |
| Equal blend | yes |
| Four bits | no |
| Fine heat | no |

Decisions use unrounded values with cut enclosure uncertainty. The common optimum concerns in-record histories and additive symmetric losses under the stated model. This experiment does not establish a guarantee for later actions, reduced precision, other observation times or visual quality.
