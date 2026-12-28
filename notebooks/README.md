# Notebook guide

[← Project overview](../README.md)

Each notebook has saved outputs. Start with the satellite dates in 01 or jump to the test years in 04.

| Stage | Questions explored |
|---|---|
| [01 · Exploratory data analysis](01_eda.ipynb) | Are the satellite and weather dates aligned? How do ET and weather patterns change across seasons? |
| [02 · Feature engineering](02_feature_engineering.ipynb) | How do we represent the annual cycle? What happens when we remove each weather variable? |
| [03 · Model training](03_model_training.ipynb) | Which of five regressors performs best against the seasonal baseline in 2014–2016? |
| [04 · Evaluation](04_evaluation.ipynb) | How well does the selected model perform on 2017–2019? Where are its largest errors? |

The EDA notebook checks and downloads the raw MODIS file if needed. The other notebooks use the processed data bundled with this repository. Evaluation also uses the saved validation scores and model, so each notebook can run independently.

[Data sources](../data/) · [Findings and charts](../reports/) · [Local setup](../README.md#run-locally)
