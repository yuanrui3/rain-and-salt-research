# Coordinate checks before comparing three lines

[Conti, Splinter and Turner, Methods](https://www.nature.com/articles/s41597-025-05935-4) distinguish the three drained scans at each endpoint from the separate instrument record during wave action. The built dune toe was 0.85 m above the floor and its crest another 0.55 m higher. This gives a useful independent scale check. Where the crest is captured, expect heights on the order of 1,400 in millimetres, or 1.4 in metres. The horizontal spans are on the order of metres. The archive guide declares millimetres. Do not use these approximate dimensions to adjust any measured position or identify the dune toe in a scan.

For the amended replay, decode all nonempty processed records twice. Require the same finite rational pair on every row when converting directly and via decimal numbers. Pool the extrema and spans over all 166 files without reporting paired differences. Look for mixed scales, extreme or repeated values, zeros and common placeholder codes. A round number alone does not demonstrate missingness. Do not delete points. Withhold comparisons if the units across phases or the interpretation of a possible placeholder remain unclear.

A plausible scale does not resolve the [translation disagreement](Registration.md). The [test](Plan.md) assumes that all six records of a run share a coordinate system and uses that run’s own horizontal window and initial relief.

## Screen before scoring

File statistics derived from [Conti, Splinter and Turner, Zenodo v1 archive 4.1](https://doi.org/10.5281/zenodo.15718380), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [source replay instructions](Results.md#reproduction).

After [publication of the amendment](https://github.com/yuanrui3/rain-and-salt-research/commit/921b1b00517e9365b00f1ca0cf26188bd02e3395), the two decoders agreed across all 166 nonempty profiles. Each has 346 to 547 coordinate pairs. File spans range from 7,568 to 10,613 horizontally and 982 to 1,683 vertically, rounded to the nearest stored unit. All are consistent in scale with millimetres. No file repeats an exact x or y. Neither column contains zero or any of ±999, ±9999, ±99999, ±32767, ±32768, ±65535. This limited screen found no evidence of a missing-value code or a change in units.

The highest recorded value per file ranges from about 1,487 to 1,850 mm. Even the lower end exceeds the nominal initial crest height. Scale agreement cannot establish that all returns came from sand. Keep every observation as planned and interpret the comparison as a test of the processed records only. A large discrepancy could reflect non-surface returns or registration error.
