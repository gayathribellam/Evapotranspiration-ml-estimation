# 🌱 Evapotranspiration Estimation

An end-to-end machine learning project that uses weather data to estimate how much water is lost through evaporation and plant transpiration in Italy.

📊 **[View the interactive dashboard](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/)** · [Browse the notebooks](#notebooks)

[EDA](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#eda) · [Feature Engineering](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#features) · [Model Training](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#training) · [Evaluation](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#evaluation) · [Prediction](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#prediction)

## 🌦️ [Estimate ET with your own weather data](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#predict)

Choose a period start date and enter average temperature (°C), relative humidity (%), wind speed at 2 m (m/s) and daily solar radiation (MJ/m²/day). Select **Estimate ET** to see the average daily rate and the total for the period. The date supplies the seasonal features. The model runs locally in your browser using the fitted Ridge coefficients and training scaler.

Use eight-day averages beginning January 1 and every eight days thereafter. The last period ends on December 31. Estimates outside the training range or region are less reliable.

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

## Notebooks

Each notebook includes its executed outputs. Open any stage directly on GitHub or follow the links in order.

| Stage | Questions explored |
|---|---|
| [01 · Exploratory data analysis](notebooks/01_eda.ipynb) | Are the satellite and weather dates aligned? How do ET and weather patterns change across seasons? |
| [02 · Feature engineering](notebooks/02_feature_engineering.ipynb) | How do we represent the annual cycle? What happens when we remove each weather variable? |
| [03 · Model training](notebooks/03_model_training.ipynb) | Which of five regressors performs best against the seasonal baseline in 2014–2016? |
| [04 · Evaluation](notebooks/04_evaluation.ipynb) | How well does the selected model perform on 2017–2019? Where are its largest errors? |

The EDA notebook checks and downloads the raw MODIS file if needed. The other notebooks use the processed data bundled with this repository. Evaluation also uses the saved validation scores and model, so each notebook can run independently.

## 🔍 What did the data reveal?

The [four notebooks](#notebooks) include 26 figures. The first two comparisons below use the 415 training periods through 2013. We then check the feature choices on 2014–2016 and evaluate the selected model on 2017–2019.

### [Why does ET fall when July gets hotter?](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#summer)

From June to July, average potential ET rises from 6.89 to 7.43 mm/day while actual ET falls from 2.84 to 2.70. Even among periods averaging 18–22°C, June averages **2.98 mm/day** across 13 periods and August **2.12 mm/day** across 24. Rainfall and soil moisture data could help explain this difference.

![ET at similar temperatures in June, July and August](reports/figures/summer.png)

### [Does humidity matter in every season?](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#weather)

Humidity and ET have a correlation of **−0.766**. After subtracting each calendar period’s usual values, the correlation drops in magnitude to **+0.007**. Splitting those differences by season reveals opposite patterns in spring (−0.25) and autumn (+0.41).

![Correlations between weather and ET departures by season](reports/figures/seasons.png)

### [What happens if we remove humidity?](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#features)

I retrained Ridge with one weather variable removed at a time. Without humidity, validation RMSE rose from **0.1232 to 0.1461 mm/day**. Removing wind changed RMSE by less than 0.00001 mm/day. A weak individual correlation can still accompany useful information when variables are combined.

![Validation errors for weather, calendar and reduced input sets](reports/figures/features.png)

### [Did Ridge outperform the seasonal average every year?](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#results)

Yes, across all three test years. The biggest improvement came in 2019, when RMSE fell from 0.1873 to 0.1347 mm/day. August was still challenging. Its mean absolute error was 0.212 mm/day, roughly twice the overall average.

![Annual test RMSE for Ridge and seasonal averages](reports/figures/years.png)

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

![MODIS and Ridge estimates from 2017 to 2019](reports/figures/preview.svg)


## 📁 Project structure

```text
data/
  raw/                 Daily POWER weather and downloaded MODIS statistics
  processed/           Weather and ET aligned by observation period
notebooks/
  01_eda.ipynb
  02_feature_engineering.ipynb
  03_model_training.ipynb
  04_evaluation.ipynb
et/
  paths.py             Shared repository paths
  fetch_data.py        Kaggle download and checksum verification
  preprocessing.py     Data checks, alignment and daily ET conversion
  features.py          Weather and seasonal features
  training.py          Model definitions, chronological splits and selection
  evaluation.py        Seasonal baseline and regression metrics
  predict.py           Batch prediction from a CSV
  report.py            Interactive charts and browser model export
  pipeline.py          End-to-end workflow
models/                Fitted Ridge pipeline with its scaler
reports/               Scores, test predictions and figures
dashboard/             Tab navigation and prediction form templates
docs/                  Generated GitHub Pages site
tests/                 Data, feature, model and dashboard checks
```

## ▶️ Run the project

Run these commands from the repository root in a Python 3.13 virtual environment.

```bash
python -m pip install -r requirements.txt
python -m et.pipeline
python -m unittest discover -s tests -v
python -m et.predict data/processed/periods.csv > estimates.csv
```

The pipeline downloads the Kaggle statistics CSV on first use and verifies its checksum. To use a local copy, place the original statistics file at `data/raw/modis.csv`. Run `python -m et.fetch_data` to fetch or verify it separately.

For your own predictions, supply a CSV with `Date` (YYYY-MM-DD), `Temperature`, `Humidity`, `Wind` and `Sunlight` in the units listed above. The prediction command uses the saved scaler and model. Only load trusted model files.

Open any of the [notebooks](#notebooks) in Jupyter or VS Code with the project environment selected. To update the site, edit `et/report.py` or `dashboard/prediction.html` or `dashboard/tabs.html`, run the pipeline and commit the regenerated `docs/index.html`. GitHub Pages serves that file from the main branch.

## 🚀 Future improvements

Compare additional weather stations, include rainfall and soil moisture, and validate against field measurements. The current model uses observed weather for the same period and has not been evaluated for forecasting future ET.
