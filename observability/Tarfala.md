# What can a lake camera tell us about the direction of freezing?

[Kirchner et al., Lake Tarfala, version 1](https://bolin.su.se/data/tarfala-kirchner-2025-ice-on-2023-1) describe an autumn 2023 sequence from a mountainside camera in Sweden. Their notes identify a thin layer on the central surface at image 277, snow there by 282 and expansion toward the margins by 289. They identify full cover at 301. This is a useful case for checking a model that always draws ice advancing inward from the bank.

The order concerns **reported visible coverage**. It does not locate the first microscopic freezing, establish that no near-shore ice existed, or identify a cause. [Kang et al. (2012), p. 243](https://tc.copernicus.org/articles/6/235/2012/tc-6-235-2012.pdf#page=9) describe early formation in shallow near-shore water and discuss wind and depth in the context of two large Canadian lakes. A shoreline-first pattern remains a useful comparison. Neither source supplies a universal rule for a different climate or basin.

## Calendar check

The catalogue lists 400 frames from 17 September through 20 October, at two-hour intervals. It describes chronological filenames and local time in the photographs at UTC+2. We used the published description only. No images, metadata embedded in images or weather records were opened.

Assume the picture numbers are consecutive, start at one and have exactly the nominal spacing. The 399 intervals would span 798 hours. For the first and last dates to agree, the first frame would have to fall between midnight inclusive and 18:00 exclusive on 17 September. The first numbered image in each dated highlight is consistent with this interval.

There is a trap in turning the highlight list into labels. Pictures 277 and 289 fall under one date heading, and 301 and 313 under another. Each pair spans exactly 24 hours at the nominal cadence. Assigning a heading's calendar date to **every** picture in its paragraph is incompatible with that cadence. This tests a reading of the prose. It is no evidence of a faulty camera clock. Use original timestamps before assigning elapsed times to individual events.

Run `python -B observability/tarfala.py` for the [interval intersection and independent minute-grid check](tarfala.py). These are calendar constraints. They cannot fill missing observations.

## Relevance to evaluation

Keep first identifiable ice, first clearly complete cover and persistence through winter separate. A series ending in October cannot by itself verify the winter condition. For a future spatial comparison, identify central and near-shore regions using independent geometry, retain obscured observations as unknown, and bracket each change between reliable frames. If the brackets overlap, leave the order unresolved. Report snow, monochrome captures, darkness and changes in visibility separately. Treat this publicly described sequence as development evidence only. It supplies no calibrated ice thickness, roughness or normal labels for this study. The [paired observation check](Order.md) shows how an obscured visit can preserve the first order while leaving the later order unresolved.

Source of the dates, ordinals and descriptions used here and in the script is N. Kirchner, A. Granebeck, J. Dahlkvist, J. Barnett and D. Lillieroth Charalambous (2025), [Bolin Centre Database, version 1](https://doi.org/10.17043/tarfala-kirchner-2025-ice-on-2023-1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected catalogue entries and derived timing constraints. No photographs are distributed.
