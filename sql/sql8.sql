USE energy_project;

-- Part A: negative prices per year
SELECT
    yr,
    SUM(price_de < 0)                                  AS negative_hours,
    COUNT(DISTINCT CASE WHEN price_de < 0 THEN day END) AS days_with_negative_price,
    ROUND(MIN(price_de), 2)                            AS lowest_price
FROM prices_clean
GROUP BY yr;

-- Part B: the 10 most negative hours
SELECT start_time, weekday, price_de
FROM prices_clean
ORDER BY price_de ASC
LIMIT 10;

-- Part C: daily spread (most expensive hour minus cheapest hour, each day)
WITH daily AS (
    SELECT
        day,
        yr,
        MAX(price_de) - MIN(price_de)  AS daily_spread
    FROM prices_clean
    GROUP BY day, yr
)
SELECT
    yr,
    ROUND(AVG(daily_spread), 2)  AS avg_daily_spread,
    ROUND(MAX(daily_spread), 2)  AS max_daily_spread
FROM daily
GROUP BY yr;