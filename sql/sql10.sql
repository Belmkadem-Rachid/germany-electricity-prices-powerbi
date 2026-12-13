USE energy_project;

WITH ranked AS (
    SELECT
        day, yr, hour_of_day, price_de,
        ROW_NUMBER() OVER (PARTITION BY day ORDER BY price_de ASC) AS price_rank
    FROM prices_clean
),
costs AS (
    SELECT
        yr,
        SUM(CASE WHEN hour_of_day BETWEEN 18 AND 21 THEN price_de * 0.25 END) AS cost_evening,
        SUM(CASE WHEN hour_of_day BETWEEN 0 AND 3   THEN price_de * 0.25 END) AS cost_night,
        SUM(CASE WHEN price_rank <= 4               THEN price_de * 0.25 END) AS cost_smart
    FROM ranked
    GROUP BY yr
)
SELECT
    yr,
    ROUND(cost_evening, 0)                AS cost_evening_eur,
    ROUND(cost_night, 0)                  AS cost_night_eur,
    ROUND(cost_smart, 0)                  AS cost_smart_eur,
    ROUND(cost_evening - cost_night, 0)   AS saving_night_eur,
    ROUND(cost_evening - cost_smart, 0)   AS saving_smart_eur
FROM costs;