# Restricting mistakes to three storms

[Plan](WeatherJoinBudgetPlan.md) · [Triple bounds](weather-join-budget.txt) · [Calculation](weather_join_budget.py) · [Checks](test_weather_join_budget.py)

Only 10 of the 220 triples among the 12 relevant storms permit a reversal. The others fail even when each selected storm independently minimizes the gap. Charging for each moved row bounds the required count between **15 and 16** across all triples. Only the triple 12, 31 and 95 could still work at 15.

A 16-link witness for that triple reduced normal drift by 0.428% while increasing roughness drift by 16.514%. The bounds for some other triples also differ by one row. Their lower bounds already exceed 16, so we kept those individual intervals open.

[The remaining 15-link case](WeatherJoinClose.md) determines the minimum across triples.
