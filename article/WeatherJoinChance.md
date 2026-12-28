# Targeted errors and random permutations answer different questions

[Plan](WeatherJoinChancePlan.md) · [Moments](weather-join-chance.txt) · [Calculation](weather_join_chance.py) · [Independent checks](test_weather_join_chance.py)

The [seven swaps](WeatherJoinLinks.md) were chosen using the observed errors. They tell us how few links can change the result. They do not estimate how often it happens.

As a mathematical control, give every permutation of the 16 sites equal probability. Compare one common order with independent orders for every storm. Both choices give the same expected difference in squared normal drift, about 5.696 × 10⁻⁹. The standard deviation rises from 3.640 × 10⁻¹⁰ to 6.710 × 10⁻¹⁰ when the orders are independent.

With independent orders the mean is 8.489 standard deviations above zero. Cantelli’s inequality gives an upper bound of **1.37%** on the probability of a nonpositive gap under that artificial distribution. This is a bound, not a measured rate. The earlier assignment minima prove probability zero for normal drift with one common order and for roughness drift under both choices.

Neither distribution models an actual renderer. The controls randomize all site assignments, unlike the sparse targeted example.

[What if only the late schedule loses alignment?](WeatherJoinLate.md)
