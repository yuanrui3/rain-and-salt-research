# What information survives a scalar forecast summary?

This is an exploratory mathematical example. Two forecasts with equal mean and variance were deliberately designed to give different choices under a band response. The example below recasts that construction on an eleven-point grid. It does not use sampled data, learned predictions or a simulator. The finite enumeration and its limits are specified here before calculation.

A forecast is an equally weighted list of integers x from 0 to 10. Its response is 10 − |x − 7|. A positive event requires a response strictly greater than a specified integer threshold. A pays +1 if positive and −1 otherwise. B pays the opposite. Abstaining pays zero and takes precedence in a tie. Forecast type is equally likely. Type I has twenty 4s, five 9s and one each of 0 and 10. Type II has three 0s, twenty-one 5s and three 10s. Compare full information, the best common action and applying the response to the mean at threshold 7.

For every multiset of five points on the same grid, compare exact event counts and optimal choices from direct evaluation, a cumulative input histogram and a response histogram. Use all thresholds from 0 to 10 inclusive. Count distinct forecasts, response histograms, event count vectors and choice vectors. Check whether two distinct responses with the same median can give different choices. Repeat at size six, including both middle order statistics. Verify the reported counts independently by counting possible multisets and middle order statistics. Retain ties.

As a limit, use two equally probable paired draws with both margins uniform over 0 and 7. Compare matching and opposite pairings for the event that the sum of their two responses exceeds 13. No timing, image quality or empirical compression claims.
