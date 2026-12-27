# Does reducing a byte gap improve a highlight?

Use the existing full-coverage witness in PatchGuard.md with frost bytes 33 (target), 34 (guarded), 35 (original). Both witness times yield the same inputs. Count the triple once. No changes to the grid, trained weights, dictionary or witness selection. Probe all 16 registered sites at phases 100, 0, 142, 251 separately for each existing material. Treat the analytic material as a second case with its own exact-state reference.

Compare floating outputs and outputs after packing via patch_replay.render and unpacking normals as byte / 127.5 minus one then renormalizing, and roughness as byte / 255. Always match the target pipeline. Fix tangent-space view along +Z. Use one overhead light and eight azimuths in 45 degree steps starting along +X at each polar angle 5, 15, 30, 60 degrees. Unit directional strength. Use the following scalar specular response as a sensitivity diagnostic. With c and d the positive normal cosines of light and view, h their normalized half vector and a = roughness squared, define
D = a² / (π (1 + (a² − 1)(n·h)²)²),
G(x) = 2x / (x + sqrt(a² + (1 − a²)x²)),
F = .04 + .96 (1 − v·h)^5,
S = D F G(c) G(d) / (4d).
Require positive c,d. No tone mapping or diffuse term.

For each material and pipeline report RMS and maximum absolute S error against frost 33 for bytes 34 and 35. Repeat changing only normals and only roughness, locking the other to the target. Count paired absolute errors larger, equal within 1e-10 or smaller after guarding. Identify the worst increase in the joint case by phase, site and direction. Reproduce with independent material calculations and scalar lighting, verify the overhead flat-normal limit and unchanged input. Do not infer visibility, player preference, measured accuracy or a general bound from this selected example.
