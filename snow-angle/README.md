# A directional check before fitting snow

Can a flat surface with an ordinary isotropic specular lobe reproduce the ordering of snow brightness across viewing directions? The [design](Plan.md) gives a necessary condition and defines which measured sweeps could falsify it. No optical responses were read to choose this design.

At fixed illumination and viewing zeniths, increasing their separation in azimuth brings the half-vector closer to the surface normal. With the specified GGX distribution and Schlick reflection, the specular term can only stay level or increase. A measured fall provides a lower bound on the mismatch of **every** shader in that family. Tilting the normal, introducing volume scattering or changing the masking law changes the question.

## Source check

The [Dumont et al. dataset](https://doi.pangaea.de/10.1594/PANGAEA.935028) separates optical measurements from simulations. The [article](https://tc.copernicus.org/articles/15/3921/2021/) reports a sensor field of view of 2.05° and overall measurement campaigns lasting 41, 45 and 94 hours for the three samples. These are separate laboratory specimens. They do not supply synchronized per-pixel normals or repeated views of one immutable surface.

We checked the final 16,567 bytes of the publisher's 114,378,843-byte ZIP using both the Python ZIP directory reader and a direct header walk. The directory identifies 160 entries, including the three selected scan names in Appendix A. The optical directory includes no separate file named readme. Its scan files have no extension. Verify the data conventions independently before interpreting any entries.

The SHA-256 digest of the directory and end record together was `8d44084b4a012d6c061ec19ccb918d7d09bb8eaffdce2a9410498e9df0748abc`. This identifies the metadata portion only. See the [source citation and license](Plan.md#source-and-geometry).
