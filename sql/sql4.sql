USE energy_project;

DROP TABLE IF EXISTS prices_clean;

CREATE TABLE prices_clean AS
SELECT
    STR_TO_DATE(start_date, '%b %e, %Y %l:%i %p')                      AS start_time,
    CAST(NULLIF(price_de, '-') AS DECIMAL(10,2))                         AS price_de,
    CAST(NULLIF(price_neighbours, '-') AS DECIMAL(10,2))                 AS price_neighbours,
    DATE(STR_TO_DATE(start_date, '%b %e, %Y %l:%i %p'))                  AS day,
    YEAR(STR_TO_DATE(start_date, '%b %e, %Y %l:%i %p'))                  AS yr,
    MONTH(STR_TO_DATE(start_date, '%b %e, %Y %l:%i %p'))                 AS month_no,
    HOUR(STR_TO_DATE(start_date, '%b %e, %Y %l:%i %p'))                  AS hour_of_day,
    DAYNAME(STR_TO_DATE(start_date, '%b %e, %Y %l:%i %p'))               AS weekday,
    DAYOFWEEK(STR_TO_DATE(start_date, '%b %e, %Y %l:%i %p')) IN (1, 7)   AS is_weekend
FROM stg_prices;

ALTER TABLE prices_clean
ADD COLUMN id INT AUTO_INCREMENT PRIMARY KEY FIRST;

SELECT COUNT(*) FROM prices_clean;
SELECT * FROM prices_clean LIMIT 10;