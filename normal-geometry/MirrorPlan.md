# Can local scores verify directional response?

Before computation, use the two marked sites of the oblique fixture. Replace the second late pair with the first reflected across y=0. Reverse the order of the second early pair to make the early records different. Swap the two late pairs. Expect all five scores at every site unchanged in both implementations because the early pairs lie in the reflection plane. Check all raw vectors for unit norm and upward orientation.

At each marked site compare the signed late difference in unit-albedo clamped cosine responses for lights (0,0,1), (0,5/13,12/13), (0,−5/13,12/13). Expect all positive individual responses, zero change under overhead light and opposite signed changes of magnitude 5√3/13 under the other two lights, reversing between sites. Check sums over sites and over the symmetric lights separately. Absolute tolerance 1e−12. No learned model or measured captures.
