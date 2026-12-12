# Data sources

## Prices - Talad Si Mueang

Talad Si Mueang (ตลาดศรีเมือง) is the central vegetable and fruit market of Ratchaburi. Its price page
(`https://www.taladsrimuang.com/app/product-price`) reads from a JSON service:

```
GET https://taladsrimuang.com:5100/price-by-filter?date=YYYY-MM-DD&building=all&search=
```

* One request returns all items of one day (about 245 items: vegetables, fruit, herbs, mushrooms). Days without data answer HTTP 404.
* History available: from 4 Jan 2022. Missing days are mostly Sundays and holidays.
* Kale items: คะน้าต้น (id 143), คะน้ายอด (id 144), คะน้าฮ่องกง (id 145), แขนงคะน้า (id 13). The project uses the first two.

| Field | Meaning |
|---|---|
| `price_pro` | low price of the day, baht per unit (`unitname`, mostly kilogram) |
| `price_pro2` | price of the previous trading day |
| `diff` | 1 when the price differs from the previous trading day |

**Validation.** `price_pro` was compared with the low price on the market's HTML price pages (`report_all.php`) for 78 kale
product-days: it matched in every case. `price_pro2` matched the high price of the HTML range in only 9 percent of cases, and its values
equal the previous day's `price_pro`, so it is not a high price. The HTML pages show a low-high range; the JSON service gives only the low
price, which is therefore used as the price of the day for the whole project.

The price of the current day can still change, so it is excluded from the daily table.

**Access.** The service host publishes no `robots.txt` (HTTP 404). Requests are sequential with a 2 second pause and a descriptive
User-Agent. The site's terms of use do not prohibit automated access; they reserve the rights to the content. For that reason the raw
responses and cleaned price tables are not part of this repository; only derived results (score tables) are published.

## Weather - Open-Meteo

Daily temperature (mean, max, min), rain (mm) and rain hours for the city centres of Kanchanaburi and Ratchaburi from the
[Open-Meteo archive API](https://open-meteo.com/en/docs/historical-weather-api). Licence CC BY 4.0. Values are reanalysis estimates for a grid
cell of about 10 km.

## Calendar

Built in `notebooks/01_make_calendar.ipynb` from public rules: Thai public holidays (`holidays`), lunar festivals (`lunardate`),
Qingming dates from published tables, and the Thai Meteorological Department seasons.

## Thai retail diesel price

Bangchak Corporation publishes a table of Bangkok retail fuel prices (baht per litre, without the local tax) for each year since 2017
(`bangchak.co.th/th/oilprice/historical?year=<year>`). The standard diesel column (Hi Diesel S) matches the diesel B7 price of PTT
on the same dates in the current EPPO price feed. The files are saved by hand as `data/external/bangchak_<year>.csv` and turned into a daily
series in notebook 13. The site is protected by bot detection, so the tables are not downloaded by script. Not committed to git.
