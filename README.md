# When Is Electricity Cheapest in Germany? (2024–2026)

A Power BI dashboard that analyses German day-ahead electricity prices and shows how much a business can save by shifting its consumption to cheap hours.

**Tools:** Python · MySQL · Power BI (DAX) · Data: [SMARD.de](https://www.smard.de) (Bundesnetzagentur)

![Price patterns](images/1_Price_patterns.png)
![Why prices move](images/2_Why_prices_move.png)
![Savings case](images/3_Savings_case.png)

The full report is in `Energy_Dashboard.pbix` (open with Power BI Desktop) and as a PDF in `Energy_Dashboard.pdf`.

## Pages

**1. Price patterns**
- Average price by hour of day, one line per year: cheapest at 13:00 (midday solar), most expensive at 19:00 (evening peak); the evening peak rises every year
- Average price by weekday: Saturday and Sunday are the cheapest days
- 2024, 2025 and 2026 by month, plus negative-price hours
- Solar effect, measured with SMARD generation data: in hours with strong sun (>20 GW) the price averages about €40/MWh vs €112/MWh otherwise, and 83% of all negative-price hours happen then
- Year-on-year KPIs compare the same dates (e.g. 1 Jan – 14 Dec in both years), so the unfinished 2026 is not compared with a full year

**2. Why prices move: sun and wind**
- Price, solar output and wind output by hour of day in one chart: the price falls exactly when solar rises
- Average price by solar output (10 GW steps): about €116/MWh below 10 GW, about €10/MWh above 40 GW
- Night price (20:00–06:00) by wind output: about €128/MWh with little wind, about €33/MWh above 40 GW
- KPI cards: strong sun €40 vs less sun €112; windy nights €75 vs calm nights €119
- Key insights (DAX text that follows the filters): the solar and wind effects above, the evening peak (about €148/MWh at 19:00, when solar has dropped to almost zero), and the regression result (each extra GW cuts about €4.1/MWh for solar and €3.0/MWh for wind)

**3. Savings case: EV fleet smart charging**
- Scenario: 20 e-vans, 1 MWh per day, charged in 4 hours
- Four strategies compared: evening charging, night timer, smart depot charging, fully flexible ("smart max")
- Wind effect: night hours (20:00–06:00) with strong wind (>20 GW onshore + offshore) cost about €75/MWh vs €119/MWh on calm nights, which is why night charging pays
- Result: smart depot charging saves about €18,900 per year (−37% of the energy cost) compared with evening charging (2024–2026, scaled to a 365-day year)

## Files
- `Energy_Dashboard.pbix`: the Power BI report
- `python/smard_loader.py` and `run_smard_loader.bat`: data update
- `python/regression.py`: regression check of the solar and wind effect
- `sql/`: MySQL cleaning scripts (sql1–sql13) and the two CSV files Power BI reads
- `Day-ahead_prices_202401010000_202601010000_Hour.csv`: raw SMARD export for 2024–2025 (input of sql1)
- `Energy_Theme_v7.json`: Power BI colour theme
- `images/`: screenshots of the three report pages

## Data
- Source: [SMARD.de](https://www.smard.de) (Bundesnetzagentur), day-ahead prices, Germany/Luxembourg bidding zone, hourly, from Jan 2024, kept up to date with the loader (currently to 14 Dec 2026; SMARD has no prices for 21 Nov 2026)
- 2024–2025 cleaned and validated in MySQL (sql1–sql11); 2026 added from SMARD chart data, converted from UTC to German local time (sql12)
- Solar and wind generation (SMARD: Photovoltaik, Wind Onshore, Wind Offshore), hourly, in a separate `generation` table linked to each price hour by id (sql13)
- Data model: prices_clean (fact table), generation (1:1 by id), Date table (marked as date table, extends to the end of the latest data year automatically, linked to prices_clean[day]; used by the Year filter and the month chart), Strategies (savings scenario)
- Modelled in Power BI; titles, subtitles and insight texts are DAX measures that follow the Year filter
- Note: wholesale prices only, without grid fees, taxes or levies. These do not change by hour, so the saving on a full electricity bill is smaller than 37%
- Note: since 1 Oct 2025 the day-ahead market trades 15-minute products. This project uses SMARD's hourly values; with 15-minute prices, smart charging could save slightly more

## Method notes
- The 20 GW thresholds for "strong sun" and "strong wind" are a simple, readable cut-off chosen for this project, not an official standard (in this data, solar peaks at about 58 GW and wind at about 53 GW)
- Sunny hours are also midday hours in spring/summer, when demand is lower. To separate the solar effect from time of day and season, I compared only the same hours (10:00–16:00) in the same months (April–September): strong sun €28/MWh vs €66/MWh without. The effect stays large, so it is not just a time-of-day effect
- Correlation with price over all hours: solar −0.43, wind −0.25 (both lower the price; solar has the stronger link in this period)
- Regression check (`python/regression.py`): price on solar GW and wind GW, holding hour of day, month, year and weekend fixed. Each extra GW of solar lowers the price by about €4.1/MWh and each extra GW of wind by about €3.0/MWh (R² 0.68). The effect appears in every year (2024, 2025 and 2026 separately)
- These are still correlations, not a causal model. The link between sun, wind and lower prices is well known (renewables have near-zero running costs), but this project does not control for demand, gas prices, imports or other factors
- SMARD publishes solar and wind about a day after the prices, so the newest ~24 hours always have prices but no generation data yet. The update script fills them in on the next run

## Automation
`python/smard_loader.py` downloads the newest prices and solar/wind data from the SMARD API and converts them to German local time. It only adds hours after the last stored hour and fills in solar/wind values that SMARD publishes later, so it can run every day.

- **Update the dashboard:** double-click `run_smard_loader.bat` (or run `python python/smard_loader.py --update-csv`). It adds the new hours to the two CSV files Power BI reads (`sql/prices_clean_2024_2026.csv`, `sql/generation_clean_2024_2026.csv`). Then click **Refresh** in Power BI.
- **Update MySQL too:** add `--mysql` (login from the environment variables MYSQL_USER, MYSQL_PASSWORD, MYSQL_HOST).

```
pip install requests pandas mysql-connector-python
python python/smard_loader.py --update-csv --mysql
```

Tested on live SMARD data (Dec 2026: prices and solar/wind identical to the project data) and with a rebuild test (removing the last days and re-running gives byte-identical CSV files; a second run adds nothing). DST days and missing hours are handled.

## Tools
- Python (pandas, requests, numpy): data download, loading and the regression check
- MySQL (data cleaning and validation)
- Power BI Desktop (data model, DAX, report design)
- Custom Power BI theme (JSON)

## Credits
Header photo: Bernd Dittrich on Unsplash

## Author
Rachid Belmkadem, master's student in Data and Discourse Studies, TU Darmstadt
