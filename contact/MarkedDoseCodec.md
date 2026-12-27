# Indexing an arbitrary signed action

A fixed-width integer can represent the [full dose response](MarkedDose.md) without storing a lookup table. Give the N+1 constant outputs ranks zero through N. Write t=N−h+1 for the suffix and u=N−w+1 for the prefix. Order the remaining ranks by t, suffix floor c, u, prefix start a and the shift b−p.

At fixed t, c and u, each prefix start has t+u−1 consecutive shifts starting at 1−u. There are u starts except at u=N+1, where the prefix is constant and has one canonical start. If T(j) and Q(j) sum the first j integers and squares respectively, the number of records before u within a floor is

    Q(u−1) + (t−1)T(u−1).

At u=N+1 add the final t+N shifts to get the size of one floor. The count before t, including constant outputs, is

    N+1 + (T(N)+1)Q(t−1) + (N+Q(N)−T(N))T(t−1).

The decoder uses two binary searches, one for each block coordinate. All remaining fields follow by integer division and remainder. At cap 255 each separately padded record needs five bytes, including one padding bit. The reference uses arbitrary-precision integers. For example the cap 65,535 case requires 79 bits for the rank alone.

[Tests](test_marked_dose_codec.py) checked every rank through cap seven and both ends of every suffix block at caps 16, 255, 1023 and 65,535. At each larger cap they sampled 512 records and compared queries with direct clipped shifts. [Plan](MarkedDoseCodecPlan.md) · [Implementation](marked_dose_codec.py) · [Results](marked-dose-codec.txt). Columns give cap, count, bits, padded bytes, padding bits and unused codes.
