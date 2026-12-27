# How many diffuse lights recover a signed normal difference?

**Five are necessary and sufficient** for the following ideal measurement. A fixed lamp l gives only

    max(0, l·u) − max(0, l·v)

for two unknown upward unit normals. We want u−v, with no prior bound on tilt below 90 degrees. Lamps are fixed in advance, may be horizontal, and have unit intensity. Assume unit diffuse albedo, no shadows, exact observations and known axes. This is a statement about differences. Individual intensities, an adaptive design or a restriction on possible normals would change the problem.

## Five suffice

Subtract the response under −x from the response under +x. Since max(0,t)−max(0,−t)=t, the result is the x component of the chord u−v, even when the two normals face different lamps. Repeat along y. The overhead response gives the z component directly. This identifies the chord. It leaves the midpoint undetermined in general.

## Why four fail

Discard duplicate lamps. Pick a horizontal direction perpendicular to none of the nonvertical lamps' horizontal projections. At this direction and its opposite, each nonvertical lamp is active exactly once. Tilt both directions slightly upward, preserving those strict signs. An overhead lamp, if present, is active twice. Across both directions there are at most five active incidences, so at one direction m at most two lamps are active. The same mask holds in an open patch around m.

The chords made by two normals in that patch contain an open ball in three dimensions. Start with a small nonzero chord d perpendicular to m. For any nearby chord h, project m onto the plane perpendicular to h and normalize to p. Then

    u,v = √(1−‖h‖²/4) p ± h/2

are upward unit normals in the patch by continuity. On that ball the observation is linear with at most two active rows. A small step in a nonzero null direction changes the chord without changing any observation. Thus even a nonlinear decoder cannot always recover the chord.

For example, use +x, ±y and +z. In units of one fifth, the ordered pairs ((−3,0,4),(−4,0,3)) and ((0,0,5),(−3,0,4)) both give (0,0,0,1). Their x differences are 1 and 3 in the same units.

## A restricted panel

For normals with z>3/5, the three independent high lamps (±3,0,4)/5 and (0,3,4)/5 always face both normals. Linear inversion then works. Two lamps still fail by the open-ball argument within a constant-mask patch. The [mirror exchange](Mirror.md) illustrates why the signed responses should be retained separately.

The [planned](FivePlan.md) [integer calculation](five.py) tested all 93,025 ordered pairs of 305 synthetic normals. Five lights recovered every chord. Dropping one horizontal light gave 52 ambiguous measurement tuples for each deletion. Dropping the overhead light gave 32. Three high lamps recovered all 4,761 restricted pairs. On the full set their linear decoder failed for 80,444 pairs, but only 28 distinct measurement tuples were shared by different chords. Decoder failure alone does not establish ambiguity. See the [exact counts](five.txt). The [independent construction](test_five.py) found a local collision for every four-light subset of nine specified lamps.

Real horizontal lamps may be occluded. This calculation does not identify roughness, verify site correspondence, or establish performance on measured images.
