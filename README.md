# 🌱 Evapotranspiration Estimation

An end-to-end machine learning project that uses weather data to estimate how much water is lost through evaporation and plant transpiration in Italy.

📊 **[View the interactive dashboard](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/)** · [Explore the notebook](analysis.ipynb)

## 🎯 Project Overview

Evapotranspiration (ET) changes throughout the year. Since we already know that water loss is generally higher in summer, how much can we improve our estimates by including weather conditions?

To answer this, I compared five regression models with the historical average ET for the same period of the year.

## 📂 Dataset

- [MODIS Italy on Kaggle](https://www.kaggle.com/datasets/haakakak/evapotranspirationmodisitaly) provides satellite estimates of actual and potential evapotranspiration.
- [NASA POWER](https://power.larc.nasa.gov/) provides daily temperature, relative humidity, wind speed and solar radiation at 43.77°N, 11.25°E.

Combining both datasets gave **691 observations** from December 2004 to December 2019. Each observation represents a regional average over a period of up to eight days.

## 🔄 Project Workflow

- Checked for missing values, duplicate dates and gaps in weather data.
- Converted ET totals to mm/day using the actual number of days in each period.
- Averaged the daily weather readings over the same dates.
- Explored monthly trends and correlations between weather variables and ET.
- Added seasonal features and compared models using 2014–2016 validation data.
- Retrained through 2016 and evaluated on 138 unseen observations from 2017–2019.

## 🤖 Models Evaluated

| Model | R² | MAE (mm/day) | RMSE (mm/day) |
|---|---:|---:|---:|
| **Ridge Regression** | **0.9727** | 0.1038 | **0.1391** |
| XGBoost | 0.9721 | 0.1046 | 0.1407 |
| Random Forest | 0.9705 | **0.1033** | 0.1446 |
| Gradient Boosting | 0.9699 | 0.1101 | 0.1461 |
| Extra Trees | 0.9691 | 0.1067 | 0.1481 |
| Seasonal Average | 0.9575 | 0.1281 | 0.1737 |

## 🏆 Results

Ridge Regression had the lowest validation RMSE. On the test data, it explained **97.27% of the variation in ET** and reduced RMSE by **19.9%** compared with the seasonal average.

![MODIS and Ridge estimates from 2017 to 2019](preview.svg)

## 💡 Key Insights

- June had the highest average ET at 2.90 mm/day, while December had the lowest at 0.72 mm/day.
- Solar radiation showed the strongest correlation with ET among the weather variables (0.951).
- Random Forest had a slightly lower average absolute error, while Ridge performed better when larger errors were given more weight.
- August was the most difficult month to estimate, with an MAE of 0.212 mm/day.

## 🛠️ Technologies Used

Python, Pandas, NumPy, Scikit-learn, XGBoost, Plotly and Jupyter Notebook.

## ▶️ Run the Project

From the repository folder with Python 3.13, run

```bash
python -m pip install -r requirements.txt
python fetch_data.py
python train.py
python predict.py periods.csv > estimates.csv
```

The downloader verifies the original Kaggle statistics file. Training regenerates the dashboard in `docs/index.html`, the model and the evaluation CSVs. The [notebook](analysis.ipynb) can be run in Jupyter with the same dependencies.

For new estimates, supply a CSV with `Date` (period start), `Temperature` (°C), `Humidity` (%), `Wind` (m/s) and `Sunlight` (MJ/m²/day). Use averages over the same observation period.

## 🚀 Future Improvements

The current model uses observed weather from one location to estimate regional ET. Testing across more weather stations and comparing predictions with field measurements would help assess how well it works at individual farms. Forecasting future ET would also require weather forecasts.

---

⭐ If you found this project useful, feel free to star the repository!
