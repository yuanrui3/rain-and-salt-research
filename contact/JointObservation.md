# Counting exact differences across several material channels

For a single site, let each entry in the observation table be an integer vector with channels between 0 and M. We want one record of a shared sequence of clipped updates that answers the final vector difference for every starting pair. The [scalar calculation](ShadedWindow.md) applies after a change of representation.

## Why a larger radix works

Set B = 2M + 1. Read the vector components in order as digits in base B. This projection is linear, so the projected difference is the same weighted sum of signed differences. Each signed digit lies in [−M,M]. If two projected differences agree, the last digits agree modulo B. Their distance is at most 2M, strictly less than B, so the digits agree exactly. Subtract them and divide by B. Repeating proves equality in every channel. This also preserves the all-zero difference and equality of every contiguous sequence of differences.

Using the ordinary storage radix M + 1 can fail. With M = 1, successive vectors (0,0), (0,1), (1,0) have distinct changes (0,1) and (1,−1). In base two the projected changes both equal one. In base three they are one and two. The larger radix is a counting device. Its digit width is unrelated to the number of bits needed by a history record.

The joint record must distinguish any pair of histories distinguished by either component group. Its class count is therefore at least the larger component count. A larger count need not cross the next power of two. The [protocol](JointPlan.md) tests whether the fixed-width requirement actually increases.

Run `python contact/test_joint_observation.py`. It compares [the projection](joint_observation.py) with direct vector contrasts on every reachable map for 1,364 invented two-channel tables. Subtracting the output at starting state zero from every output suffices because subtracting any two such answers recovers their contrast.

## Calibration

The [comparison](JointResults.md) missed the planned minimum of nine neural sites. The joint width exceeded both separate widths at five neural sites and three analytic sites. At every site the roughness width exceeded the normal width. The remaining sites required the same number of bits for joint observation as for roughness alone. Equal widths can still conceal different class counts.

For each decoder one site's stored normal stayed constant over all 256 inputs. It therefore needed zero bits to answer a normal difference there. This does not imply that its continuous normal was constant. At zero input the x and y components were exactly zero at all sites and rounded to code 128. Both shader implementations gave the same integer codes, including those ties.

The [report audit](joint_report_check.py) checks the sites in pairs, counts crossings of powers of two, locates exact ties and checks the roughness rows against the [previous scalar results](ShadedResults.md). It shares the original shader inputs and tuple counter with the scorer.

The [normal encoding protocol](NormalCellsPlan.md) tests how far apart the original directions can be when their three stored bytes agree. The [angular results](NormalCellsResults.md) separate reconstruction error from the largest change that shares one code. The [two-channel protocol](TwoChannelPlan.md) asks how these errors change when the decoder reconstructs the third component. See the [two-byte results](TwoChannelResults.md) and [constant third component check](ConstantZ.md).
