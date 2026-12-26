# When can sites share one archive?

The [per-site counts](ActionCountResults.md) assume a fixed observation table and a query about one site. They do not give a total for a map of sites. The distinction is whether the histories can vary independently, even if the tables differ.

## One transfer for every site

Suppose every site receives exactly the same sequence of signed integer updates with the same cap. Initial states may differ. The [full transfer](RecoveryWindow.md) already answers every site's query using its own observation table. At cap 255 one 23-bit rank therefore suffices for any number of sites, excluding initial conditions, observation tables and the mapping from sites to this shared transfer.

The exact minimum for the joint query can be smaller. Stack the site tables into one vector table, then use the [difference-preserving projection](JointObservation.md) and the [action count](ActionCount.md). This works even when different sites can be queried at different starting pairs or with different allowed continuations. Equality for every vector answer implies equality for any one component at its chosen query. Conversely a difference in a vector answer is witnessed by at least one site.

## Independently chosen transfers

If each site can realize every history independently and the reader can request any site, the exact number of joint classes is the product of the site counts. Any two tuples differing in one component have a distinguishing query there. A mixed-radix number encodes the tuple. Round to a whole number of bits once after multiplication. For two sites with three classes each, nine classes require four bits. For three such sites, 27 classes require five bits, one fewer than three separate two-bit records.

## A counterexample to sharing by weather alone

Take cap two and identical tables (0,0,1). A shared zero update leaves a site at state one unchanged. A local +1 at the other site sends that same state to two. The final action increment is one at the first site and zero at the second. A single common map with identical initial states and no record of that local action cannot answer both queries. Real sites may also have coupled updates between the two extremes. Neither multiplying per-site counts nor assuming one common transfer establishes their exact budget.

Run `python contact/test_shared_archive.py` to compare projected counts with direct queries on small invented tables.

## Which two histories remained indistinguishable?

The [eight-bit neural result](SharedArchiveResults.md) has exactly one fewer class than there are update maps at horizon zero. After seeing this count we checked every pair of constant maps. Consider two sequences of 255 steps, one entirely negative and the other entirely positive. The first sends every starting state to zero and the second sends every state to 255.

Without the action both branches agree under either history. With the action the low history compares states 0 and 1. All 16 rounded roughness tables give the same value at those two inputs. The high history stays at 255 because the action clips. Both histories therefore answer every terminal contrast query identically. This pair accounts for the entire deficit of one.

Now apply one shared positive step before the action. The low history compares states 1 and 2, whose codes differ by one at every site. The high history still gives zero. Even one site can separate this particular pair after that step. The proof of full separation uses the joint count across all sites.

Run `python contact/test_shared_endpoints.py` for the constant-map witness and `python contact/shared_archive_audit.py` to check all reported widths against individual counts.

When some sites deviate, the [local exception count](SparseSites.md) gives the cost of preserving their full update maps for later simulation.
