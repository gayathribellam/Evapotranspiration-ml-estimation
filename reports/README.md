# What did the data reveal?

[← Project overview](../README.md)

[Model scores](scores.csv) · [Period predictions](predictions.csv) · [Evaluation notebook](../notebooks/04_evaluation.ipynb)

The [four notebooks](../notebooks/) include 26 figures. The first two comparisons below use the 415 training periods through 2013. We then check the feature choices on 2014–2016 and evaluate the selected model on 2017–2019.

### [Why does ET fall when July gets hotter?](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#summer)

From June to July, average potential ET rises from 6.89 to 7.43 mm/day while actual ET falls from 2.84 to 2.70. Even among periods averaging 18–22°C, June averages **2.98 mm/day** across 13 periods and August **2.12 mm/day** across 24. Rainfall and soil moisture data could help explain this difference.

![ET at similar temperatures in June, July and August](figures/summer.png)

### [Does humidity matter in every season?](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#weather)

Humidity and ET have a correlation of **−0.766**. After subtracting each calendar period’s usual values, the correlation drops in magnitude to **+0.007**. Splitting those differences by season reveals opposite patterns in spring (−0.25) and autumn (+0.41).

![Correlations between weather and ET departures by season](figures/seasons.png)

### [What happens if we remove humidity?](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#features)

I retrained Ridge with one weather variable removed at a time. Without humidity, validation RMSE rose from **0.1232 to 0.1461 mm/day**. Removing wind changed RMSE by less than 0.00001 mm/day. A weak individual correlation can still accompany useful information when variables are combined.

![Validation errors for weather, calendar and reduced input sets](figures/features.png)

### [Did Ridge outperform the seasonal average every year?](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#results)

Yes, across all three test years. The biggest improvement came in 2019, when RMSE fell from 0.1873 to 0.1347 mm/day. August was still challenging. Its mean absolute error was 0.212 mm/day, roughly twice the overall average.

![Annual test RMSE for Ridge and seasonal averages](figures/years.png)

## Test results for 2017–2019

| Model | R² | MAE (mm/day) | RMSE (mm/day) |
|---|---:|---:|---:|
| **Ridge Regression** | **0.9727** | 0.1038 | **0.1391** |
| XGBoost | 0.9721 | 0.1046 | 0.1407 |
| Random Forest | 0.9705 | **0.1033** | 0.1446 |
| Gradient Boosting | 0.9699 | 0.1101 | 0.1461 |
| Extra Trees | 0.9691 | 0.1067 | 0.1481 |
| Seasonal Average | 0.9575 | 0.1281 | 0.1737 |

## Observed and estimated ET

Ridge Regression had the lowest validation RMSE. On the test data, it explained **97.27% of the variation in ET** and reduced RMSE by **19.9%** compared with the seasonal average.

![MODIS and Ridge estimates from 2017 to 2019](figures/preview.svg)
