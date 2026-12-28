# What can change when one number moves by one step?

[Design](BoundaryFixturePlan.md) · [Order-specific inputs](foot-boundary-snapshot.txt) · [Exporter](foot_boundary_snapshot.py) · [Validation](foot_boundary_fixture.py) · [Perturbation test](test_foot_boundary_fixture.py)

The maximum number of phases retaining the mean reversal at five bits was 200. We moved one roughness value at phase 173 to the next representable binary64 value toward one. The maximum stayed at 200. The earliest offset attaining it moved from 314218438900733824 to 314218438900733328 in units of 2⁻⁶⁰. That difference of 496 units is about 4.3 × 10⁻¹⁶ of a code step. The experiment probes numerical sensitivity without assuming any specific hardware discrepancy.

To keep the [offset calculation](BoundaryOffset.md) exact, both the event sweep and its independent interval check operate on the original endpoints. Each run also verifies the neural outputs against them to within 10⁻¹² and checks that centered code decisions from 4 through 16 bits agree. The [continuous phase study](BoundaryPhase.md) continues to run directly on the neural material.

Each line of the snapshot begins with a phase ID and contains 65 pairs of integers in units of 2⁻⁶⁰. Within a pair the order is stamp first, then wash first. Only shared sites with unequal film contribute. At 11 seconds we list the 24 retained sites followed by the 17 departing sites. At 12 seconds we list the same 24 retained sites. Each group is ordered by increasing x then y. The exporter writes to standard output. The archived bytes have a fixed checksum. A new export from a different numerical environment may differ in its last bits even if the live checks pass.
