# Can one row order reverse the ranking?

[Plan](RegistrationRankPlan.md) · [Results and orders](registration-rank.txt) · [Calculation](registration_rank.py) · [Checks](test_registration_rank.py)

Yes, in **3 of 114 strict comparisons**. In the [same synthetic fixture](Registration.md), the table had lower registered normal action error than the neural predictor at 3, 7 and 8 seconds. At each time a common reassignment of the stamped rows could reverse that comparison. No strict roughness ranking reversed. Of the 66 registered ties, 22 could split. The seven and eight second states coincide, so those outcomes repeat one comparison.

For each method pair, the cost of assigning a stamped row to an omitted row is the difference between the methods’ two action errors on that link. We optimized this difference directly. Subtracting two independently optimized errors would allow the methods to see different assignments. Each row in the results names one permutation from the order list. We checked the dual inequalities and replayed the reported permutation against both signed material changes.

[How far must a row move?](RegistrationRadius.md)
