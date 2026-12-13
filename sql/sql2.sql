USE energy_project;

-- CHECK 1: rows per year (expect 8784 for 2024, 8760 for 2025)
SELECT RIGHT(SUBSTRING_INDEX(start_date, ' ', 3), 4) AS yr, COUNT(*) AS hours
FROM stg_prices
GROUP BY yr;

-- CHECK 2: missing or strange prices ("-", empty, or with a comma like 1,234.56)
SELECT
    SUM(price_de = '-')        AS dash_values,
    SUM(price_de = '')         AS empty_values,
    SUM(price_de LIKE '%,%')   AS values_with_comma
FROM stg_prices;

-- CHECK 3: can MySQL read every date? (expect 0 failures)
SELECT COUNT(*) AS bad_dates
FROM stg_prices
WHERE STR_TO_DATE(start_date, '%b %e, %Y %l:%i %p') IS NULL;

-- CHECK 4: days that do not have 24 hours (time change days)
SELECT DATE(STR_TO_DATE(start_date, '%b %e, %Y %l:%i %p')) AS day, COUNT(*) AS hours
FROM stg_prices
GROUP BY day
HAVING hours <> 24;

-- CHECK 5: lowest and highest price
SELECT MIN(CAST(REPLACE(price_de, ',', '') AS DECIMAL(10,2))) AS min_price,
       MAX(CAST(REPLACE(price_de, ',', '') AS DECIMAL(10,2))) AS max_price
FROM stg_prices
WHERE price_de <> '-';