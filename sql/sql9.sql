USE energy_project;

-- Part A: average prices per year
SELECT
    yr,
    ROUND(AVG(price_de), 2)                          AS avg_germany,
    ROUND(AVG(price_neighbours), 2)                  AS avg_neighbours,
    ROUND(AVG(price_de - price_neighbours), 2)       AS avg_difference,
    ROUND(100 * AVG(price_de < price_neighbours), 1) AS pct_hours_germany_cheaper
FROM prices_clean
GROUP BY yr;

-- Part B: difference by hour of day
SELECT
    hour_of_day,
    ROUND(AVG(price_de), 2)                     AS avg_germany,
    ROUND(AVG(price_neighbours), 2)             AS avg_neighbours,
    ROUND(AVG(price_de - price_neighbours), 2)  AS difference
FROM prices_clean
GROUP BY hour_of_day
ORDER BY hour_of_day;