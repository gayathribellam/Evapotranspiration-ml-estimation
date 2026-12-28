# Evapotranspiration estimation

How much water leaves the land through evaporation and plant transpiration? I compared weather-based estimates with a simple seasonal average using 691 satellite observation periods in Italy from 2004 to 2019.

**[Explore the dashboard](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/)** · [Estimate water loss](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#prediction) · [Read the findings](reports/) · [Data sources](data/)

## How much did weather help?

On 138 periods in 2017–2019, Ridge regression reduced root mean squared error by **19.9%** compared with the seasonal average, from 0.1737 to 0.1391 mm/day. August remained difficult. Its average absolute error was about twice the overall average.

![MODIS and Ridge estimates from 2017 to 2019](reports/figures/preview.svg)

The model uses weather observed during the same period at one location to estimate regional water loss. Forecasting and transfer to other regions still need testing.

## Notebooks

Read the [four executed notebooks](notebooks/) or explore each question in the browser.

| Question | Notebook | Dashboard |
|---|---|---|
| Why does actual ET fall as July gets hotter? | [01 · Exploration](notebooks/01_eda.ipynb) | [Explore](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#eda) |
| How much does humidity help? | [02 · Features](notebooks/02_feature_engineering.ipynb) | [Explore](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#features) |
| Which model won on 2014–2016? | [03 · Training](notebooks/03_model_training.ipynb) | [Explore](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#training) |
| Where are the largest errors? | [04 · Evaluation](notebooks/04_evaluation.ipynb) | [Explore](https://gayathribellam.github.io/Evapotranspiration-ml-estimation/#evaluation) |

## Try a prediction

Choose a period start date and enter average temperature (°C), relative humidity (%), wind speed at 2 m (m/s) and daily solar radiation (MJ/m²/day). Select **Estimate ET** to see the average daily rate and the total for the period. The date supplies the seasonal features. The model runs locally in your browser using the fitted Ridge coefficients and training scaler.

Use eight-day averages beginning January 1 and every eight days thereafter. The last period ends on December 31. Estimates outside the training range or region are less reliable.

## Project files

- [Data](data/) → [preprocessing](et/preprocessing.py) → [features](et/features.py) → [training](et/training.py) → [evaluation](et/evaluation.py)
- [Saved model](models/) → [CSV predictions](et/predict.py) or [browser interface](dashboard/)
- [Pipeline](et/pipeline.py) → [reports](reports/) and [generated GitHub Pages site](docs/index.html)
- [Tests](tests/) check the pipeline.

## Run locally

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

## Next steps

Compare additional weather stations, include rainfall and soil moisture, and validate against field measurements. The current model uses observed weather for the same period and has not been evaluated for forecasting future ET.
