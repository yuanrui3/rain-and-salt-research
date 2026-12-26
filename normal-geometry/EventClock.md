# Counting the records needed for several sampled events

The [aligned countdown](AlignedClock.md) preserves one sampled event and bounds its continuous timing error. If only observation indices matter, a smaller table can also serve several events. Assume fixed future forcing and a known common countdown T in [0,L]. Each event has its own known nonnegative delay d after that countdown. All observation times use the same spacing s > 0 from the save, with observation zero included. Event indices are ceil((T+d)/s). This excludes strict crossings at equality and events whose delays depend on the saved state.

## Necessary and sufficient record count

Make one sorted set C of all distinct numbers ks − d in [0,L), over integers k and all delays. The exact minimum number of codes for the joint vector of event indices is

    1 + |C|.

Each coordinate is nondecreasing. At a cut it keeps its old value and immediately to the right at least one coordinate increases permanently. Thus all intervals between successive cuts have distinct vectors and none can be combined. If zero is a cut its first class is a singleton. A cut at L would have no class to its right. Encoding the number of cuts strictly below T and decoding to the right endpoint of that class realizes the bound. The right endpoint can be a poor estimate of continuous time.

Under a shift by s with T ≥ s, the rank drops by the number of distinct residues of the delays modulo s. The half-open interval [T−s,T) contains one cut per distinct residue. Shared phases thus cost no extra codes, even when events occur many observations apart.

## Example budget

For the [constant cooling example](RepeatSaveResults.md), L is below 4,504 seconds. Each distinct phase on a ten-second grid contributes at most 451 cuts. Even 100 phases need at most 45,101 liquid records, within the 45,247 available. This bound counts per-cell records only. The delay table, lookup cost and reliable handling of boundaries are separate issues. A new weather forecast can change the entire table. No statement here concerns recovering physical state or arbitrary neural material trajectories.

Run `python normal-geometry/test_event_clock.py` for exact rational enumeration, duplicates, endpoints and translations.
