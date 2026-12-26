# Can two pooled scores determine the action error?

In the [single-site calculation](SharedErrors.md), a repeated input constrains the four signed errors within a record. Here a label can recur anywhere. Each label denotes one complete deterministic error lookup, including the reference inputs. Use positive rational record weights and let brackets denote their normalized average. For a scalar table f, each row supplies its four values a,b,c,d in the same order as before.

    E = ⟨(a²+b²+c²+d²)/4⟩
    I = ⟨((b−a)−(d−c))²⟩
    A = ⟨((b−a)²+(d−c)²)/2⟩

Knowing E and I determines A **for every table** exactly when A is a constant multiple of I as a quadratic form. This tests universal recoverability. A particular score pair may still determine A when the test fails, for instance E = 0.

## Two examples

With equally weighted rows AAAB and ACCA, the first row alone gives A = I/2 and the second gives A = I/4. Pooling loses the allocation of interaction error. Values for labels A,B,C of (1,17,1)/32 or (3,3,11)/32 both give E = 37/1024 and I = 1/8. The action losses differ by a factor of two, 1/16 versus 1/32.

Sharing can also restore identification. For equally weighted ABAB and ABBA the first interaction vanishes while both rows have identical action loss. Together they give A = I/2. Replacing the second row by CDDC preserves each row's equality pattern yet lets the first action loss vary independently of the second.

## Why weights matter

Consider ABCD with ABCD reordered to ABDC in the second row. Write x and y for the two action differences in the first row. The second row has differences x and −y. With equal weights the cross terms in (x−y)² and (x+y)² cancel, so I = 2A. Unequal weights leave a cross term and x,y can vary independently. Identifiability disappears even though no label changed.

Enumerating all 4,140 partitions of eight positions gives 3,422 ambiguous patterns with equal row weights and 3,442 with weights 1 and 2/3. Exactly 20 patterns lost identification, each starting from A = I/2. None gained it. These counts describe equality patterns, without any frequency assumption about game data. A [classification for arbitrary positive weights](WeightIntervals.md) explains why those 20 patterns change and gives a test for larger collections.

## Proof and constructive test

The [algorithm](pooled_identification.py) tests the indicator of each label and each co-occurring pair. Singletons give diagonal coefficients. Subtracting the two singleton scores from a pair score gives the mixed coefficient. Other mixed coefficients vanish. Thus a common ratio A/I on probes with positive I, and zero A on all others, proves proportionality. If all probes vanish use ratio zero. This requires only a bounded number of dictionary operations per record on average, excluding rational arithmetic costs.

Otherwise construct two tables with equal I and unequal A. A probe with zero I and positive A can be paired with the zero table. In the remaining case take probes p and q with distinct ratios. Write B for the symmetric bilinear form of each quadratic score, indexed by that score. Set

    z = q − B_I(p,q) p / I(p).

Now B_I(p,z) = 0. If B_A(p,z) is nonzero use p+z and p−z. Otherwise set u = p+z and v = I(p)z − I(z)p. Then B_I(u,v) = 0 and B_A(u,v) = I(p)A(z) − I(z)A(p) is nonzero by the original ratio difference. Use u+v and u−v.

Finally center each table by its weighted endpoint mean. Let g be the second centered E minus the first. Add (1+g)/2 to the first table and (1−g)/2 to the second. These offsets equalize E while preserving both difference scores. Scale both tables together until all errors have magnitude below one. This proves necessity even for bounded errors. For a common roughness target of 1/2, predictions (1+e)/2 realize half each error and divide all losses by four. Unit normals can use the paired construction in [the single-site proof](SharedErrors.md). Proportionality extends coordinatewise to vector losses. No fixed trained decoder or actual material is assumed.

The [independent check](test_pooled_identification.py) compares dense matrices and directly recomputes all three scores for constructed witnesses. All examples use invented labels.
