# Evapotranspiration Estimation using Machine Learning 🌦️🚜

## 🎯 Project Overview
Evapotranspiration (ET) is a critical component of the water cycle, representing the sum of evaporation from the land surface plus transpiration from plants. Accurately estimating ET is essential for optimal irrigation planning, agricultural water management, and climate modeling.

This project utilizes machine learning regression techniques to estimate ET based on standard meteorological observations. By leveraging ensemble models like XGBoost and Random Forest, the project aims to achieve highly accurate predictions that can supplement or replace expensive physical sensors.

## 📊 Dataset
The models are being trained and evaluated on a meteorological dataset comprising **10,000+ observations**. 

**Key Features (Predictors):**
* `Mean Temperature (°C)`
* `Relative Humidity (%)`
* `Solar Radiation (MJ/m²/day)`
* `Wind Speed (m/s)`

**Target Variable:** 
* `Evapotranspiration Rate (mm/day)`

## 🔄 Methodology
1. **Data Preprocessing:** 
   * Handling missing values using median imputation for continuous variables.
   * Removing anomalous readings (outliers) caused by sensor errors.
2. **Feature Engineering:** 
   * Extracting temporal features (month, season) to capture cyclical climate trends.
   * Scaling numerical features using standard scaling.
3. **Modeling:** 
   * Benchmarking multiple regression models, focusing on tree-based ensemble methods (**Random Forest** and **XGBoost**).
   * Performing hyperparameter tuning to optimize tree depth, learning rate, and estimators.

## 🚀 Current Status
* **Status:** Actively refactoring code and rebuilding the ML pipeline.
* **Next Steps:** Train the baseline XGBoost and Random Forest models, evaluate R² and RMSE metrics, and upload the final Jupyter Notebooks.

## 🛠️ Technologies Used
* **Languages:** Python
* **Data Processing:** Pandas, NumPy
* **Machine Learning:** Scikit-learn, XGBoost
* **Visualization:** Matplotlib, Seaborn
