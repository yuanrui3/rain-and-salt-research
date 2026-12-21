# Which errors survive subtraction?

A change can be more accurate than either of the two readings used to compute it. Suppose a stored value adds the same offset to the roughness in both branches. Subtraction removes the offset. If the two errors have opposite signs, subtraction adds their magnitudes. A test that controls each endpoint separately must allow for the second case even when it never happens.

## Relation to functional quantization

[Misra, Goyal and Varshney](https://arxiv.org/abs/0811.3617) designed scalar quantizers for a downstream computation using high-resolution mean-square analysis. [Basu, Seo and Varshney](https://arxiv.org/abs/2204.02586) studied function computation with a distortion threshold using hypergraphs, including distributed coding settings. Both precede this experiment. Here we fix a single patch, require one common code for both readings and check every pair with no probability model. The question is how many labels that specific response needs when the decoder separately reconstructs each material output. We make no claim to a new theory of functional compression.

## An exact scalar test

At site s with full coverage let e(i,s) be the roughness after encoding and decoding frost index i, minus its original roughness. For coverage g the error becomes g e(i,s) by the [fixed material formula](Coverage.md). For histories i and j at this site with coverages g and h, the error in their signed response is

    g e(i,s) − h e(j,s).

Taking the maximum absolute value over every i,j,g,h gives exactly

    max(0, maxᵢ e(i,s)) − min(0, minᵢ e(i,s)).

Each endpoint ranges between these two extremes, and either extreme can be attained independently. The maximum over sites comes **after** the subtraction. Combining a positive error at one site and a negative error at a different site would test a change of location. This calculation allows independent masks and inputs, a superset of the states that may arise in a particular weather simulation.

For normals, normalization means the error vector need not scale linearly with coverage. The [chord bound](Coverage.md) and triangle inequality still give a safe upper limit of twice the largest full-coverage endpoint chord. The checks on five masks per branch can reveal a violation of that bound. They do not replace the argument for intermediate masks.

## Why two indistinguishable inputs constrain any decoder

Give the decoder the same coverage and coordinates for two inputs. If the labels are identical it must produce identical outputs. The decoded difference then vanishes. Whenever the original pair differs beyond tolerance somewhere, those inputs require distinct labels. A set of mutually separated inputs therefore gives a lower bound on the alphabet size. No consecutive-bin assumption is needed. This reasoning requires a single fixed decoder for independently encoded readings. It does not cover a decoder that receives auxiliary history or a joint code for a pair of visits.

## Independent numerical checks

[One program](signed.py) uses the ordinary material and an [independent reconstruction](audit.py) of its features and outputs. Both read the same frozen parameters. The first comparison forms signed responses and then subtracts them. The second subtracts endpoints first. It uses nested hypotenuse operations for vectors. Each path checks the 5,886 unordered pairs of distinct even inputs. The [mask check](bounds.py) covers 1,090 possible input and coverage combinations for each branch, or 1,188,100 ordered pairs at each of 16 sites per material. This is an exhaustive calculation over that grid, with no statistical independence assumption.

The [stream check](test_stream.py) illustrates the proposed implicit mapping. It discards the low bit of each frost index and stores the remaining seven bits with no shared table. The decoder doubles each label. Packed groups of eight readings occupy seven bytes. A finite record saves exactly floor(N/8) bytes if its length is already known, ignoring any alignment or container overhead. The saving concerns this one frost stream. The [state collision](Methods.md) limits what it could replace.
