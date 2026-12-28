# How the weather and satellite data fit together

[← Project overview](../README.md)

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

## Files used by the notebooks

- [Daily weather](raw/weather.csv) contains the NASA POWER readings.
- Run `python -m et.fetch_data` from the repository root to download and verify `data/raw/modis.csv`.
- [Aligned periods](processed/periods.csv) contains the joined observations used for modeling. See [preprocessing](../et/preprocessing.py) for date alignment and unit conversion.

[Start the exploratory analysis](../notebooks/01_eda.ipynb)
