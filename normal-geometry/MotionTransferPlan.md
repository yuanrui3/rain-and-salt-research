# Does the transport result depend on the motion?

After the single y-axis path in FrameHold.md, freeze five further motions. Use the same four inspected synthetic training fields, paired slope method, header policies, widths and two chord representations. No model selection. Motion, not sample identity, changes. Each path uses i=0,...,80 and t=2πi/80. All angles below are degrees, right-hand active rotations acting on column vectors. Use exact identity at the two endpoints.

1. Rotate about x by the original triangle angle 0.25 min(i,80−i).
2. Rotate about (1,1,0)/√2 by the same triangle angle.
3. Rotate about z by that angle (pure twist).
4. Use Ry(5(1−cos t)) Rx(5 sin t).
5. Use Rz(15 sin t) Ry(5(1−cos t)) Rx(5 sin t).

Report the original and transported RMS and peak chord jumps after undoing motion, peak endpoint angle, maximum relative drift, number of failed frames and return RMS per field and policy. Report switches and final differing headers. Check each matrix is a proper rotation and keeps the required directions upward. Keep overflows and failures. Require unchanged headers for the two representations. Test whether transport strictly reduces chord RMS for every field and policy with no accuracy failures on every path, and separately whether transported retention improves on transported refresh in all fields. Ties within 1e−12 count as no improvement. Report passes and detrimental cases for each path. This is a synthetic orientation test, not a new storm split or perceptual validation.
