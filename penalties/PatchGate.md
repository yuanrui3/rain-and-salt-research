# A one-level frost bound transfers to shading at shared coverage

For the registered patch, **one frost level guarantees at most one roughness byte and one byte per normal component** for any common mask in [0,1]. The largest unrounded bounds were 0.629726 roughness levels and 0.082078 normal-component levels, rounding upward. The corresponding angle bound is below 0.036884 degrees. A scan of all 256 coverage bytes attained a one-byte difference in each channel group in every phase and material. Very small changes can cross rounding thresholds.

For code i write roughness as 0.09 + g Rᵢ and the unnormalized normal as (g sᵢ, 1), where g is the common mask. The frost fraction is already in both coefficients. The correction is fixed before masking. Its component clamp limits the roughness coefficient to between 0.18 and 0.66 times that fraction, so final roughness clipping is inactive. Recover sᵢ by dividing the horizontal components of the unit-mask normal by its vertical component. Adjacent roughness differs by at most |ΔR|.

For unit directions u and v with lengths a and b before normalization, the squared distance before normalization is (a−b)² + ab ‖u−v‖². Both lengths are at least one. Thus the chord after normalization is at most g ‖Δs‖, which bounds every component. The angle is at most twice the arcsine of half the slope difference norm. Scaling by 255 for roughness or 127.5 for components gives the two raw byte bounds. Values separated by strictly less than one level cannot differ by two after rounding.

The algebra covers continuous masks. Coefficient extrema are numerical, independently checked against scalar waves for all 217 adjacent pairs at 16 centres, four phases and two materials. This implication requires the same mask, coordinates, phase and material on each side. A forecast must establish its own frost error bound. A [two-channel test](PatchJoint.md) allows coverage to change by one byte as well. The result makes no prediction about perceived image quality.

[Plan](PatchGatePlan.md) · [Calculation](patch_gate.py) · [Independent check](test_patch_gate.py) · [Results](patch-gate.txt)

Rows give material, phase, raw roughness and normal-component bounds in byte levels, angle bound in degrees, sufficient-test flag and maximum rounded roughness and component differences in the coverage scan.
