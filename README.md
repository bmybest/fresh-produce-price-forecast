# Thai kale price forecast

Forecasting the wholesale price of kale (คะน้าต้น, คะน้ายอด) at Talad Si Mueang, the central vegetable and fruit market of Ratchaburi,
**47 days ahead**, using calendar/season and weather information.

## Questions

1. How well can the price 47 days ahead be predicted with simple rules (baselines)?
2. Do calendar events (Chinese New Year, Vegetarian Festival, Songkran, holidays) and seasons improve on them?
3. Do rain and temperature in Kanchanaburi and Ratchaburi improve on them?

## Data

| Data | Source | Period |
|---|---|---|
| Daily wholesale price of kale (baht/kg, low price of the day) | Talad Si Mueang price service | Jan 2022 - Dec 2026, about 1,430 reported days per product |
| Daily rain and temperature, Kanchanaburi and Ratchaburi | Open-Meteo archive API | 2018 - Nov 2026 |
| Thai public holidays, lunar festivals, seasons | `holidays` and `lunardate` packages | built for 2015 - 2027 |

Details, field definitions and checks are in [`docs/data_sources.md`](docs/data_sources.md).

## Method

**Target.** The price of day `d`, forecast on day `d - 47` using only information available on that day.

**Baselines**

| Name | Rule |
|---|---|
| `last_value` | the latest known price stays |
| `mean_7`, `mean_30` | average of the last 7 or 30 days |
| `last_year` | price around the same date one year earlier (7-day centred mean) |
| `seasonal_change` | latest price scaled by the change seen over the same period last year |

**Models.** Gradient boosting (`HistGradientBoostingRegressor`, shallow trees, regularised) predicts the price change between the
forecast origin and the target day. Three feature sets, each adding to the previous one:

1. `gbm_price`: price at the origin, 7- and 30-day averages, price around the same day last year
2. `gbm_price_calendar`: adds month, day of year, Thai holiday flag and days to the next festival, all known in advance
3. `gbm_price_calendar_weather`: adds 30/60/90-day rain and temperature of both provinces up to the forecast origin

Two blends average `last_year` with the calendar model and with the calendar + weather model.

**Validation.** The last 365 days of each series are the test period. The models are refitted every 30 days using only rows whose
price was already known at the forecast origin of the first day of that block, so no future information is used.
Scores are MAE (baht/kg) and WAPE (sum of absolute errors divided by the sum of actual prices, in percent), computed on the days
where every method has a forecast and a price was reported.

## Results

WAPE in percent, 47-day horizon, test period Dec 2025 - Dec 2026 (lower is better):

| Method | Kale (whole) | Kale tips | Average |
|---|---|---|---|
| `last_value` | 69.6 | 50.8 | 60.2 |
| `mean_30` | 68.1 | 50.5 | 59.3 |
| `last_year` | 46.9 | 37.1 | 42.0 |
| `seasonal_change` | 66.6 | 55.9 | 61.3 |
| `gbm_price` | 55.5 | 39.1 | 47.3 |
| `gbm_price_calendar` | 49.4 | 36.5 | 43.0 |
| `gbm_price_calendar_weather` | 55.5 | 38.0 | 46.8 |
| blend: `last_year` + calendar model | **41.7** | **32.2** | **37.0** |
| blend: `last_year` + calendar + weather model | 45.4 | 32.5 | 39.0 |

* Calendar features improve the price-only model (47.3 to 43.0 average WAPE).
* Weather features did not help in this setup: with about 1,400 training days and 14 weather features the model overfits.
  This does not show that weather has no effect on the price.
* No single model beats the `last_year` baseline, but averaging the two does (37.0 against 42.0), because their errors differ.
* The blends were introduced after the first comparison on this test year, and only one test year is used.
  Their scores are indicative and need confirmation on other periods.

Full tables: [`results/baseline_metrics.csv`](results/baseline_metrics.csv) and [`results/model_metrics.csv`](results/model_metrics.csv).

## Repository

```
notebooks/
  config.py                    products, weather points, forecast horizon
  01_make_calendar.ipynb       event calendar and daily calendar features
  02_fetch_weather.ipynb       daily weather from Open-Meteo
  03_fetch_prices.ipynb        daily kale prices from the market's price service
  04_build_price_table.ipynb   clean daily price table
  05_baseline_forecast.ipynb   baseline forecasts and scores
  06_feature_model.ipynb       gradient-boosting models and blends
data/reference/                calendar and weather tables
results/                       score tables
docs/data_sources.md           data sources, fields and checks
```

## Limitations

* One market (Ratchaburi central market); not a national average and not a farm-gate or retail price.
* The price is the low price of the day. The service does not give the high price.
* Weather from Open-Meteo is a reanalysis estimate for a grid cell, not a station measurement.
* One test year; results may differ in other years.

## Data and attribution

* Prices: Talad Si Mueang (taladsrimuang.com). The raw price data belongs to the market and is not included in this repository.
* Weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0).
* Calendar tables are built with the Python packages `lunardate` and `holidays`.
