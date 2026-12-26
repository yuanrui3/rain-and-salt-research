# One common update with local exceptions

The [sharing analysis](SharedArchive.md) treats identical update maps and independently chosen maps. A middle case arises when a few sites have their own update maps. Here the reader needs the full transfer at each site so the simulation can resume from any input. This is a different requirement from answering a bounded set of roughness queries.

Suppose m labeled sites use at most k exceptions to a common map, with 2k < m. A site counts as an exception only if its transfer differs from the common map. Different weather histories can produce the same map. Let M be the number of possible transfers. Assume any set of up to k exceptions is allowed and each exceptional site can choose any other transfer independently.

The majority map is unique. For exactly j exceptions, choose their locations and give each one of M−1 alternatives. The number of distinct tuples is therefore

    M × sum over j = 0,...,k of choose(m,j) × (M−1)^j.

Every tuple is distinguishable because a reader can select a differing site and an input where the maps disagree. To index the tuples, order by majority map, then number of exceptions, then the increasing list of their site indices, then their ranks among the other maps. The decoder needs the site order, cap and exception limit.

The strict majority condition matters. With two sites and one exception, either entry of a mismatched pair could be called the common map. The formula would double count those pairs. A second limitation is physical feasibility. If a local disturbance can change only one particular update, some of the alternatives counted above may be impossible. The count is then an upper bound. It cannot establish that real sites follow a shared trajectory or that a small exception limit suffices.

For 16 sites and cap 255 there are 5,559,936 possible transfers. One common map requires 23 bits. Allowing up to one exception raises the requirement to 49 bits, and two raise it to 75 bits. Independent unrestricted transfers require 359 bits when ranked jointly. These fixed widths already account for the choice of exceptional sites. They exclude initial conditions and index construction. Run `python contact/test_sparse_sites.py` to check the arithmetic and enumerate smaller examples.

The [encoder and fallback](SparseCodec.md) show why the exception limit can fail when two time windows are combined.
