USE energy_project;

-- Part A: each month, 2024 vs 2025
SELECT
    month_no,
    MONTHNAME(MIN(start_time))                                   AS month_name,
    ROUND(AVG(price_de), 2)                                      AS avg_price,
    ROUND(AVG(CASE WHEN yr = 2024 THEN price_de END), 2)         AS avg_2024,
    ROUND(AVG(CASE WHEN yr = 2025 THEN price_de END), 2)         AS avg_2025,
    SUM(price_de < 0)                                            AS negative_hours
FROM prices_clean
GROUP BY month_no
ORDER BY month_no;

-- Part B: seasons
SELECT
    CASE
        WHEN month_no IN (12, 1, 2) THEN '1 Winter'
        WHEN month_no IN (3, 4, 5)  THEN '2 Spring'
        WHEN month_no IN (6, 7, 8)  THEN '3 Summer'
        ELSE                             '4 Autumn'
    END                         AS season,
    ROUND(AVG(price_de), 2)     AS avg_price,
    SUM(price_de < 0)           AS negative_hours
FROM prices_clean
GROUP BY season
ORDER BY season;