# How many messages does a menu of pulse times require?

For the [binary rime rule](DelayedTime.md), the answer on a small interval is exact. If there are N possible pulse times, **N + 1 messages** suffice to reproduce every symbol. Allowing as many as 175 wrong timestamps per trajectory saves no messages. Allowing 176 makes one message sufficient.

For example, 2,000 possible pulse times require 11 bits for zero errors. What the encoder must preserve is the position of a threshold among the possible times. More bits spent on a generic heat grid may still leave two distinct decisions in the same grid cell.

## Domain and convention

Let I run from 1799.999 to 1800.001 seconds, inclusive. The N choices are the centers of equal subintervals of I. Initial heat is h*(q) for any real q in I. The encoder knows the choices and the initial heat, but the actual pulse time t is supplied only to the decoder. All other parameters are fixed as in the [plan](PulseMenuPlan.md). A message is the sole information about initial heat. The count refers to the size of the required alphabet. A fixed-length binary representation uses the ceiling of its base-two logarithm.

## Why just two symbol sequences occur

Write A for the cooling magnitude, B for liquid damping and P for the pulse size. Just before t the cell has been frozen for P/A + (t − q)/3600 hours, always positive here. The post-pulse heat is A(q − t)/3600.

* If q < t, some ice survives. At any observation s after the pulse, ice depth is A(s − q)/3600 and the rime clock reads P/A + (s − q)/3600 hours. These are the cold-side limiting formulas evaluated with pulse time q.
* If q ≥ t, including exact melting, the rime resets. The new freezing time in seconds is

      w = t + (3600/B) log(1 + B(q − t)/3600).

  Since 0 ≤ log(1 + x) ≤ x for x ≥ 0, t ≤ w ≤ q. After w the warm-side limiting formulas apply with pulse time w, also in I.

All stamps starting at 1810 s therefore use a limiting formula with an effective time in I. Within either formula both unrounded channels decrease or stay constant as the effective time increases. Rounding, clamping and suppression preserve that order. The [rational endpoint check](pulse_menu.py) found **zero changes and zero unresolved stamps** between the endpoints for each side. At 1800 s itself, even without the pulse, ice depth cannot exceed P + A/3600. Its coverage before rounding is below 10, so this first symbol is always zero, including a simultaneous pulse. Thus each branch has a single full sequence throughout the rectangle. They differ at 351 of 541 stamps.

## Encoding and converse

Send the number of choices less than or equal to q. For a one-based choice index at most that number, use the warm sequence. Otherwise use the cold one. Each of the N + 1 counts occurs, including both extremes. If two counts share a message, choose the index one above the smaller count. The true sequences then differ at 351 stamps but the prediction is the same. At least one error count reaches 176. Conversely, take the cold sequence and replace 175 of its differing symbols by the warm ones. This fixed answer makes 175 errors for cold and 176 for warm.

| Choices | Messages through 175 errors | Bits |
|---:|---:|---:|
| 1 | 2 | 1 |
| 2 | 3 | 2 |
| 256 | 257 | 9 |
| 2,000 | 2,001 | 11 |

As an independent numerical check, a 55-digit forward calculation for menus of 2, 5 and 32 choices used every subinterval boundary against every choice. All 590,772 symbols agreed with the two-sequence rule. The [output](pulse-menu.txt) reports each panel separately. The proof covers equality by the stipulated reset convention. Boundary representatives do not test equality.

These are worst-case counts on a deliberately narrow domain. Exact real comparisons, shared decoder knowledge and free access to the future choice are assumptions. The result gives no storage estimate for an engine, no prevalence estimate and no claim about real rime.

[Average mistakes](PulseMean.md) give a different message requirement under independent uniform times.
