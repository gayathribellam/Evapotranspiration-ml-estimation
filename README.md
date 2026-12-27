# Estimating regional evapotranspiration in Italy

![MODIS and Ridge estimates over the three test years](preview.svg)

[Download the dashboard](https://raw.githubusercontent.com/gayathribellam/Evapotranspiration-ml-estimation/main/dashboard.html) and open the saved HTML file in a browser for the interactive report. It runs offline. The question is how closely period-average weather and the annual cycle can reproduce a regional satellite estimate.

## Results on 138 unseen periods, 2017–2019

|Model|R²|MAE (mm/day)|RMSE (mm/day)|
|---|---:|---:|---:|
|Ridge|0.9727|0.1038|0.1391|
|XGBoost|0.9721|0.1046|0.1407|
|Random forest|0.9705|0.1033|0.1446|
|Gradient boosting|0.9699|0.1101|0.1461|
|Extra trees|0.9691|0.1067|0.1481|
|Seasonal mean|0.9575|0.1281|0.1737|

Ridge reduced RMSE by 19.9% relative to the historical mean for the same start day of the year. Random forest had the smallest MAE. Small differences between models may vary across years.

## Data and interpretation

- [Kaggle MODIS Italy](https://www.kaggle.com/datasets/haakakak/evapotranspirationmodisitaly) supplies MOD16A2GF-006-Statistics.csv. Save as modis.csv. The local file was checked byte for byte against Kaggle. The listing gives no clear redistribution license, so the raw file stays local.
- weather.csv is the local NASA POWER daily export POWER_Point_Daily_20040101_20191231_043d77N_011d25E_LST.csv. One point represents weather at 43.77 N, 11.25 E. Its footprint differs from the satellite region.
- Select ET_500m for aid0001. Treat the exported Mean as scaled mm per composite. Divide by eight days or the remaining five or six days at year end. Average the matching daily weather. Every period has complete weather. Duplicate dates, gaps and invalid mean ranges fail validation.
- The 691 periods run from December 2004 through 2019. Mean daily ET peaks in June at 2.90 mm and drops to 0.72 in December. Solar radiation has the strongest raw weather correlation (0.951). Seasonality contributes to that relationship. The notebook also compares within-season anomalies.
- Training uses 415 periods through 2013. Choose by RMSE on 138 periods in 2014–16. Refit through 2016 for the test. Inputs include three annual sine/cosine pairs and four weather means. No contemporaneous satellite variables enter the predictors. Ridge standardizes within each fit.
- August has the highest test MAE (0.212 mm/day). Regional averaging smooths variability. These estimates rely on observed same-period weather and have no independent field or future forecast validation.

## Reproduce with Python 3.13

    python -m pip install -r requirements.txt
    python fetch_data.py
    python train.py
    python predict.py periods.csv > estimates.csv

Run [analysis.ipynb](analysis.ipynb) in a Jupyter kernel with the same dependencies for additional exploration. Training writes periods.csv, predictions.csv, scores.csv, model.joblib and dashboard.html. The saved Ridge model uses data through 2016 so the test scores are reproducible.

For new inference supply CSV columns Date (ISO composite start), Temperature (°C), Humidity (%), Wind (m/s) and Sunlight (MJ/m²/day). Use means over the same composite window. Output is period-average mm/day. Only load trusted local model files.
