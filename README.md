# Bus Service Accessibility Analytics

A data pipeline and interactive dashboard for analysing and predicting bus stop accessibility, built as a Big Data coursework project.

## Overview

This project processes bus timetable and route data to compute an **accessibility score** for each bus stop, classify stops into service tiers, and provide an interactive dashboard for exploring the results and predicting the tier of hypothetical stops.

## What's in this repo

| File | Description |
|---|---|
| `Big data Coursework.ipynb` | Main notebook: data ingestion, feature engineering (PySpark), clustering, and model training |
| `app_combined_v2.py` | Streamlit dashboard for exploring stop accessibility, clustering insights, model comparison, and live predictions |
| `rf_accessibility_model.pkl` | Trained Random Forest classifier |
| `feature_cols.pkl` | List of feature columns used by the model |
| `feature_ranges.json` | Min/max/mean ranges for each feature (used for dashboard slider defaults) |
| `model_metrics.json` | Accuracy and confusion matrix for the trained model(s) |
| `bus_accessibility.db` | SQLite database containing the scored stop data (`stop_accessibility_scored` table) |
| `timetables_data_catalogue.csv` | Source timetable dataset |
| `stop_features_output.csv` | Engineered feature table output from the notebook pipeline |

> Note: the raw trip records file (`stop_trip_records_full.csv`, ~548MB) is excluded from this repo due to GitHub's file size limits. See the notebook for how it's used during ingestion.

## Accessibility features

Each stop is scored using a composite index built from:
- **Total visits** — daily bus arrivals
- **Distinct routes** — number of unique lines serving the stop
- **Inverse gap** — measure of service frequency (1 / average headway)
- **Service span** — daily operating hours
- **Weekend ratio** — weekend service level relative to weekdays

Stops are grouped into three tiers: **Under-Served**, **Adequate**, and **Well-Served**.

## Running the dashboard

```bash
pip install streamlit joblib pandas numpy scikit-learn
streamlit run app_combined_v2.py
```

Make sure `rf_accessibility_model.pkl`, `feature_cols.pkl`, `feature_ranges.json`, `model_metrics.json`, and `bus_accessibility.db` are in the same folder as `app_combined_v2.py`.

## Dashboard features

- **Overview** — browse and filter all scored stops, view tier distribution
- **Clustering** — explore K-Means, Bisecting K-Means, and Gaussian Mixture cluster assignments
- **Model comparison** — compare classifier accuracy and feature importances
- **Predict a stop** — adjust sliders to simulate a hypothetical stop and predict its accessibility tier, with predictions logged to the database

## Tech stack

PySpark · scikit-learn · Streamlit · SQLite · pandas
