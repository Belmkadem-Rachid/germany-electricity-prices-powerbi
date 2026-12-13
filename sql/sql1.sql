SET GLOBAL local_infile = 1;
USE energy_project;

DROP TABLE IF EXISTS stg_prices;
CREATE TABLE stg_prices (
    start_date        VARCHAR(30),
    end_date          VARCHAR(30),
    price_de          VARCHAR(20),
    price_neighbours  VARCHAR(20)
);

LOAD DATA LOCAL INFILE 'C:/Users/belmk/Desktop/energy-project/Day-ahead_prices_202401010000_202601010000_Hour.csv'
INTO TABLE stg_prices
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ';'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(start_date, end_date, price_de, price_neighbours,
 @d1,@d2,@d3,@d4,@d5,@d6,@d7,@d8,@d9,@d10,@d11,@d12,@d13,@d14,@d15);

SELECT COUNT(*) FROM stg_prices;
SELECT * FROM stg_prices LIMIT 10;