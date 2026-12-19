# Which parts of surface memory have already been demonstrated?

Dorsey, Pedersen and Hanrahan, [Flow and Changes in Appearance](https://graphics.cs.yale.edu/sites/default/files/dorsey_flow.pdf), §§3–4, and the [authors’ overview](https://graphics.stanford.edu/papers/flow/).

## Physical storage

The model indexes absorbed water and the concentration of each loose deposit by surface coordinates (§3). Flow can remove deposits and return them elsewhere (§3.3). The environment controls where rain lands through a precomputed exposure map. Some examples simplify evaporation to a constant rate (§3.4). Surface saturation and the deposit mixture affect the shaded result (§3.5). The building example passes surface maps to a separate renderer (§4).

That is already a mechanism for changing appearance at a fixed site through physical state. Even when two sites finish equally wet, the amount of deposited material can distinguish them. This last example is a consequence of the representation. We did not find a paired estimate of its magnitude in the reported examples.

## Two closer comparisons

[Günther, Rohmer and Grosch](https://www2.in.tu-clausthal.de/~cgstore/publications/old/MaterialAging.pdf), §§4.3–4.5, track material quantities in a surface atlas. Water affects rust and decay, and evaporates. They apply aging rules probabilistically to accommodate quantized material amounts and avoid periodic visible jumps. The compositor derives appearance including tangent-space normals and specularity. This work already connects evolving local state to shading detail. It also makes a distinction important for our design. Identical weather does not imply identical internal random choices.

[Liu and Ritschel](https://arxiv.org/html/2410.07128v1), §§4.1–4.3 and 6.1–6.3, fit a continuous appearance process per exemplar. They compare local image statistics for relightable materials, demonstrate temporal coherence, and examine how the adaptive Heun solver allocates steps during warm-up and generation. They discuss stiffness during training and a change of activation to address it. None of those observations establishes a failure of their inference method under a new schedule. A different test would hold the initial realization fixed and ask how much a particular site's response to an earlier intervention changes when an intermediate update moves.

The three papers establish precedents for stored physical state, evolving material detail and coherent learned appearance. Our narrower comparison crosses changes in physical history with changes in update timing, then measures signed effects and absolute levels at the same sites. We found no such crossed score in the cited sections. This targeted comparison cannot establish priority.

## What a fair test must preserve

A model receiving only current wetness may fail because its input omits a persistent deposit. A comparison against that model alone would conflate the value of memory with the value of learning. Retain a physical baseline with access to the same forcing history and a separate comparison in which both materials receive the same physical state. Report branch levels as well as the signed contrast. A stain that survives drying need not be an error.

For the narrower question, vary event order and the solver schedule independently. With a stochastic rain source, preserve the same realized drops within each history across schedules. Resetting the random seed alone cannot establish that step-dependent sampling produced the same arrivals. Compare event identities, times, locations and amounts before attributing any difference to the update rule.

Separate external events from internal sampling. Match exogenous weather across schedules. If the simulator approximates reactions by random draws, couple those draws by the physical events they represent when that correspondence is justified. Do not force a later collision to occur in both runs when an earlier intervention prevents it. If the randomness has no defensible correspondence, compare distributions across independent replicates and leave the individual replay claim open. These recommendations do not change the deterministic physical updates in our existing comparison.
