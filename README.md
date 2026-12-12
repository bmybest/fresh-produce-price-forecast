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
| Daily USD/THB exchange rate and Brent crude price | FRED (`DEXTHUS`, `DCOILBRENTEU`) | 2021 onward |
| Thai retail diesel price (Hi Diesel S) | Bangchak historical tables; yearly CSV inputs for notebook 13 | Optional; source CSVs are not included |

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
forecast origin and the target day. Four feature sets, each adding to the previous one:

1. `gbm_price`: price at the origin, 7- and 30-day averages, price around the same day last year
2. `gbm_price_calendar`: adds month, day of year, Thai holiday flag and days to the next festival, all known in advance
3. `gbm_calendar_weather`: adds 30/60/90-day rain and temperature of both provinces up to the forecast origin (14 features)
4. `gbm_calendar_weather_small`: adds only 60-day rain and 30-day maximum temperature of both provinces (4 features)

Two blends average `last_year` with the calendar model and with the small-weather model.

**Validation.** Three test periods of 365 days each (Dec 2023 - Dec 2024, Dec 2024 - Dec 2025, Dec 2025 - Dec 2026). Each period is
forecast with models trained only on earlier data, refitted every 30 days using only rows whose price was already known at the
forecast origin of the first day of that block, so no future information is used. Scores are MAE (baht/kg) and WAPE (sum of absolute
errors divided by the sum of actual prices, in percent), computed on the days where every method has a forecast and a price was reported.

## Results

WAPE in percent at a 47-day horizon, averaged over kale (whole) and kale tips (lower is better):

| Method | Dec 2025 - Dec 2026 | Dec 2024 - Dec 2025 | Dec 2023 - Dec 2024 | Average |
|---|---|---|---|---|
| `last_value` | 60.2 | 57.6 | 63.6 | 60.5 |
| `mean_30` | 59.3 | 54.2 | 65.8 | 59.8 |
| `last_year` | 42.0 | 57.8 | 72.5 | 57.4 |
| `seasonal_change` | 61.2 | 90.2 | 139.5 | 97.0 |
| `gbm_price` | 47.3 | 51.2 | 50.0 | **49.5** |
| `gbm_price_calendar` | 43.0 | 61.8 | 56.2 | 53.6 |
| `gbm_calendar_weather` | 46.8 | 56.5 | 58.8 | 54.0 |
| `gbm_calendar_weather_small` | 45.4 | 52.0 | 56.4 | 51.3 |
| blend: `last_year` + calendar model | 37.0 | 54.8 | 57.8 | 49.8 |
| blend: `last_year` + small-weather model | 38.0 | 52.0 | 59.2 | 49.8 |

* The price-only model has the lowest average WAPE among the tested model variants (49.5). It beats `last_year` in two of the three periods, but loses in the latest period (47.3 vs 42.0), so no method wins in every period.
* The `last_year` baseline is strong in the latest year (42.0) but weak in the two earlier ones (57.8 and 72.5): the price pattern of one year
  does not repeat reliably in the next. The same instability appears in `seasonal_change`.
* Calendar and weather features did not improve on the price-only model on average (53.6 and 51.3 against 49.5). Calendar features helped in the
  latest period only, and cutting weather from 14 to 4 features reduced the damage. With 700-1,400 training days, extra features mostly add noise.
  This does not show that calendar or weather have no effect on the price, only that this setup cannot detect it.
* Averaging `last_year` with a model gives the best result in the latest period (37.0) and about the same as the price-only model on average (49.8).

### Prices of other vegetables

The market service lists about 245 items per day, so the prices of 184 other vegetables and fruit (priced per kilogram, at least
1,000 days of history, kale excluded) were tested as predictors (`07_related_vegetables.ipynb`, matrices in `08_matrix_report.ipynb`).
The service gives prices only, not traded volumes.

![Relationship matrix](results/figures/relationship_matrix.png)

* The strongest and most stable signal is the kale price itself: when it is above its 365-day average it tends to fall over the next
  47 days (Spearman correlation about -0.7, same sign in every year from 2023 to 2026).
* Leafy vegetables show the same pattern: lettuce, oak lettuces, celery and coriander, when above their own yearly average,
  precede a kale price fall (correlation -0.4 to -0.5). They are also correlated with the kale price's own deviation,
  and after removing it their relationship with the kale change is close to zero (right half of the matrix, about -0.1).
  They mostly reflect a shared seasonal price cycle, not an independent effect.
* Co-movement is strong within the leafy group: the two kale products move almost together (0.96), and lettuce, dill and Thai
  coriander follow kale most closely (0.58-0.64); green and red oak lettuce move together (0.90).
* Jackfruit, mandarins and other seasonal fruit keep a correlation after the removal, but with about 190 candidates some
  correlations arise by chance, so they are not treated as findings.

![Co-movement matrix](results/figures/comovement_matrix.png)

Models using the top 3, 5 or 10 items (chosen only from data before each test period) were compared with the price-only model:

![Accuracy matrix](results/figures/accuracy_matrix.png)

* Items added to the model lower the average WAPE slightly (48.3-48.4 against 49.5), mostly in the oldest test period for kale tips
  and in the latest one for whole kale. In the middle period they are worse. The gain is within the variation between periods.
* The selection is stable for a few leafy items (lettuce, green and red oak, celery, coriander root) and changes for the rest:

![Selection matrix](results/figures/selection_matrix.png)

### Substitution: other vegetables expensive or missing

Hypothesis: when other leafy vegetables are expensive or not on sale, buyers turn to kale (`09_substitution_factors.ipynb`).
Substitutes: Taiwanese, flowering and common choy sum, Chinese cabbage, Chinese morning glory, green cabbage and Chinese broccoli.
Factors: how far the substitutes' prices are above their yearly average, their 30-day price change, and the share of substitute items
without a price on the market's daily list ("not on sale"). The market lists substitutes on 97.6 percent of item-days, so missing items are rare.

| Factor | Same time: correlation with kale price vs its yearly average | After removing the monthly pattern | 47 days ahead: correlation with kale price change |
|---|---|---|---|
| Substitutes' price above yearly average | +0.56 | +0.46 | -0.37 |
| Substitute items missing from the list (14-day share) | +0.50 to +0.53 | +0.42 | -0.33 |

* At the same time the hypothesis fits: when substitutes are expensive or missing from the list, kale is also expensive, and this holds
  after removing the monthly pattern. A same-time correlation cannot tell substitution apart from a shared cause such as weather that
  affects all leafy vegetables, so it shows that the prices move together, not why.
* For forecasting 47 days ahead the sign reverses (-0.37): high prices tend to fall back, as with the kale price itself.
* Substitute-price features lower average WAPE from 49.5 to 48.5, but beat the reference in only 2 of 6 series-period comparisons; missing-share features average 49.6, and all four factors average 49.0. The result is not a consistent improvement across test periods.

Full tables: [`results/baseline_metrics.csv`](results/baseline_metrics.csv), [`results/model_metrics.csv`](results/model_metrics.csv), [`results/related_items.csv`](results/related_items.csv),
[`results/related_selection.csv`](results/related_selection.csv), [`results/related_metrics.csv`](results/related_metrics.csv),
[`results/substitution_correlations.csv`](results/substitution_correlations.csv) and [`results/substitution_metrics.csv`](results/substitution_metrics.csv). Figures are in `results/figures/`.

### External factors: exchange rate and oil price

Daily USD/THB and Brent oil (in baht) from FRED were tested as factors for transport cost. Each series is used as a 30-day change, a 90-day change and a deviation from its 365-day mean, all known 47 days before the target date.

| Model | Average WAPE (%) |
|---|---|
| gbm_price_dev (no external factor) | 49.5 |
| gbm_ext_fx (USD/THB) | 50.4 |
| gbm_ext_oil (Brent in baht) | 51.5 |
| gbm_ext_all | 49.9 |

Neither factor improved the forecast. The 47-day correlations are weak (Brent 90-day change about 0.2, USD/THB about 0.1) and the sign is not stable across years. Notebook 13 prepares a daily Thai retail diesel series from Bangchak yearly CSV files, but those source files were not present for this run, so diesel was not included in the reported tests.

Full tables: `results/external_correlations.csv`, `results/external_metrics.csv`.

### Tuning the price model

Changes to the price-only model, scored on the same days and periods (notebook 12). `better` counts in how many of the 6 series-period combinations the variant beats `gbm_price`.

| Variant | Average WAPE (%) | better |
|---|---|---|
| `gbm_price` (reference) | 49.5 | - |
| absolute-error loss | 49.2 | 4 of 6 |
| log-ratio target (`gbm_log`) | **45.6** | 6 of 6 |
| log-ratio target + absolute-error loss | 46.3 | 5 of 6 |
| log-ratio target + absolute-error loss + 7 more price features | 47.0 | 4 of 6 |
| the same, average of 5 seeds | 46.1 | 4 of 6 |
| 7 more price features, price-change target | 51.6 | 4 of 6 |
| average of the 5-seed model and `last_year` | 47.2 | 4 of 6 |

* Predicting the **relative** change (log of target price over origin price) instead of the change in baht gave the clearest gain, 49.5 to 45.6, and the only one that holds in every combination.
* Absolute-error loss alone changed little. The extra price features helped only with the log target and mostly in the oldest period; with the baht target they hurt.
* The log-ratio variant was chosen after seeing these results on the same three periods, so its gain is probably a little optimistic.
* **Intervals**: the 10%-90% quantile models contain the real price on only 54-63% of days, against 80% intended, so they are too narrow and should not be read as reliable ranges.
* **Price level** (will the price be above its 365-day mean?): except for `last_value` (46.7%), the tested methods are right on 54-56% of days, little better than chance.
* **Price bands** (lowest, middle and highest third of days by real price): errors are largest when prices are low. In the lowest third WAPE is 56-74% for the 5-seed log-ratio model and 73-116% for `gbm_price` and `last_year`; in the highest third it is 36-51%. Most of the gain of the log-ratio models comes from the low and middle bands, not the high one.

Full tables: `results/tuning_metrics.csv`, `results/tuning_interval.csv`, `results/tuning_level.csv`, `results/tuning_by_price_band.csv`.

## Repository

```
notebooks/
  config.py                    products, weather points, forecast horizon
  01_make_calendar.ipynb       event calendar and daily calendar features
  02_fetch_weather.ipynb       daily weather from Open-Meteo
  03_fetch_prices.ipynb        daily kale prices from the market's price service
  04_build_price_table.ipynb   clean daily price table
  05_baseline_forecast.ipynb   baseline forecasts and scores
  06_feature_model.ipynb       gradient-boosting models, blends and three-period backtest
  07_related_vegetables.ipynb  prices of other items as predictors of the kale price
  08_matrix_report.ipynb       relationship, co-movement, accuracy and selection matrices
  09_substitution_factors.ipynb  substitute vegetables expensive or missing as factors
  10_fetch_external.ipynb      exchange rate and Brent oil price from FRED
  11_external_factors.ipynb    exchange rate, oil and diesel price as factors
  12_tune_price_model.ipynb    loss, target, extra price features, seeds, blends, intervals
  13_prepare_diesel.ipynb      Bangchak yearly CSV files to a daily diesel price series
data/reference/                calendar and weather tables
results/                       score tables
docs/data_sources.md           data sources, fields and checks
```

## Limitations

* One market (Ratchaburi central market); not a national average and not a farm-gate or retail price.
* The price is the low price of the day. The service does not give the high price.
* Weather from Open-Meteo is a reanalysis estimate for a grid cell, not a station measurement.
* Three test years and two series; the scores vary strongly from year to year, so small differences between methods are not conclusive.

## Data and attribution

* Prices: Talad Si Mueang (taladsrimuang.com). The raw price data belongs to the market and is not included in this repository.
* Weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0).
* Exchange-rate and Brent oil series: Federal Reserve Bank of St. Louis FRED.
* Optional Thai retail fuel history: Bangchak Corporation historical price tables; source CSVs are not included.
* Calendar tables are built with the Python packages `lunardate` and `holidays`.
