# Revision before testing the replacement family

The original constants in GapCertificatePlan.md pin the reading at *every* time. A single required jump already rules it out. Direct checks at lengths three and four failed the single-jump deletion criterion. Preserve those failures, and check the original through length 64. Keep the other checks and the same N,R,D and jump strings.

Replace the high constant 3R by a sequence equal to 3R initially and 3R−(T−2) thereafter. Replace the low constant R by R+(T−2) until its final value R. In zero-based time use these proposed deletion witnesses relative to the middle 2R. Removing the high sequence allows t−(T−1), removing the low one allows t. Removing the jump into time k allows t before k and t−(T−1) thereafter. Check the bounds on every witness before reporting a tight result. This is a post-failure construction, not the original prediction.
