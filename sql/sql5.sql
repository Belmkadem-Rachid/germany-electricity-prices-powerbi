USE energy_project;

SELECT
    hour_of_day,
    ROUND(AVG(price_de), 2)  AS avg_price,
    ROUND(MIN(price_de), 2)  AS min_price,
    ROUND(MAX(price_de), 2)  AS max_price,
    SUM(price_de < 0)        AS negative_hours
FROM prices_clean
GROUP BY hour_of_day
ORDER BY hour_of_day;