USE energy_project;

WITH depot_hours AS (
    SELECT
        day, yr, price_de,
        ROW_NUMBER() OVER (PARTITION BY day ORDER BY price_de ASC) AS price_rank
    FROM prices_clean
    WHERE hour_of_day >= 20 OR hour_of_day < 6
),
costs AS (
    SELECT
        yr,
        SUM(CASE WHEN price_rank <= 4 THEN price_de * 0.25 END) AS cost_smart_depot
    FROM depot_hours
    GROUP BY yr
)
SELECT
    yr,
    ROUND(cost_smart_depot, 0) AS cost_smart_depot_eur
FROM costs;