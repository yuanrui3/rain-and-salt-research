# Intermediate goals can invalidate a saved class before the byte changes

With 12 fractional bits the [binary update table](QuietCodec.md) uses 971 classes. Allow the midpoint as a third goal and two old classes become ambiguous. Neither changes the displayed decision immediately. Their members can produce different decisions after a later sequence of binary goals. The corrected three-goal partition needs 973 classes, still ten bits per cell.

At five goals 324 old classes become ambiguous, again with no immediate differences. At nine goals two of those classes can give different bytes right away. For example, starting indices 1535 and 1536 share an old class. With goal 3584 their unrounded updates are 2047.25 and 2048. The midpoint is 2048.

## Counting the table too

Five and nine equally spaced goals give the same 1,297 classes on the finer grid. The goal sets are nested, so equal class counts imply identical stable partitions. [Shifting the internal goals](QuietAlignment.md) by two units can separate every state. Stabilization takes six and five updates respectively. With nine goals the direct transition table costs 23,348 bytes. Even at 65,536 sites the packed field and table together exceed the raw fixed-width baseline by 6,964 bytes. The [block comparison](QuietRadix.md) examines another way to encode raw states for the binary case.

Each main row gives fractional bits, equal subdivisions, new classes, stabilization horizon, index bits, table bytes, old classes with immediate disagreement and old classes with different binary successor classes. The last count includes immediate disagreements. Witness lines give the first adjacent pair and integer goal for these two failure types. Field rows give cells, raw bytes and packed bytes including the transition table without a conversion array.

```
3 2 7 3 3 23 0 2
witness none
witness 0 1 4
4096 2048 1559
65536 32768 24599
3 4 9 3 4 47 1 4
witness 2 3 6
witness 0 1 4
4096 2048 2095
65536 32768 32815
3 8 9 3 4 83 1 4
witness 2 3 5
witness 0 1 3
4096 2048 2131
65536 32768 32851
12 2 973 10 10 5840 0 2
witness none
witness 1 2 2048
4096 6656 10960
65536 106496 87760
12 4 1297 6 11 12972 0 324
witness none
witness 1 2 2048
4096 6656 18604
65536 106496 103084
12 8 1297 5 11 23348 2 324
witness 1535 1536 3584
witness 1 2 512
4096 6656 28980
65536 106496 113460
```

Run `python -B inheritance/test_quiet_goals.py` for the [planned checks](QuietGoalsPlan.md). Backward propagation through independently rounded tables reconstructs every boundary. For each challenge the test replays the new goal and a distinguishing binary suffix, possibly empty. These synthetic class counts depend on grid alignment and the permitted goals. They do not estimate the frequency of failures in weather data.
