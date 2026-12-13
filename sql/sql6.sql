USE energy_project;

-- Part A: weekday vs weekend
SELECT
    CASE WHEN is_weekend = 1 THEN 'Weekend' ELSE 'Weekday' END  AS day_type,
    ROUND(AVG(price_de), 2)   AS avg_price,
    SUM(price_de < 0)         AS negative_hours,
    COUNT(*)                  AS total_hours
FROM prices_clean
GROUP BY day_type;

-- Part B: each day of the week
SELECT
    weekday,
    ROUND(AVG(price_de), 2)   AS avg_price,
    SUM(price_de < 0)         AS negative_hours
FROM prices_clean
GROUP BY weekday, DAYOFWEEK(start_time)
ORDER BY DAYOFWEEK(start_time);