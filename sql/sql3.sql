USE energy_project;

SELECT COUNT(*) AS negative_hours
FROM stg_prices
WHERE CAST(price_de AS DECIMAL(10,2)) < 0;