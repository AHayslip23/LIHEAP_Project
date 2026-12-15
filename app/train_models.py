"""
Train the two deployment models used by the dashboard's forecast and scenario pages.
 
Run once from the app folder (and again whenever Predictive_Features.csv changes):
    python train_models.py
 
Saves models/scenario_models.joblib with both fitted models plus the metadata
the app needs (feature lists, interval widths, the months the models cover).

Model choice (Predictive_Modeling_Revised.ipynb / Model_Validation.ipynb, no policy indicators,
train Feb 2023 - Dec 2024, test Jan - Aug 2025):
  CalFresh: Huber linear regression (alpha 1.0, epsilon 1.1) - best by CV RMSE (0.034) and on test (1.7% MAPE).
  Food bank: Huber linear regression (alpha 0.01, epsilon 1.1) - CV RMSE 0.248, essentially tied with the
             random forest (0.245), but 10.8% test MAPE vs 17.2% on the same zip-months as the naive forecast
             (11.4% vs 18.9% on all test rows), so the linear model is deployed.
The deployed models are refit on every month with outcome data (Feb 2023 - Aug 2025).
"""

#load in the libaries 
from pathlib import Path
 
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import HuberRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

#load in the data 
APP_DIR = Path(__file__).resolve().parent
DATA_PATH = APP_DIR.parent / "data" / "Modeling" / "Predictive_Features.csv"
OUT = APP_DIR / "models" / "scenario_models.joblib"

#define regression model features 
CORE = ["LIHEAP_lag1", "LIHEAP_lag2", "LIHEAP_lag3", "LIHEAP_lag1_per_1k_HH",
        "Log_Households", "Poverty_Rate", "Unemployment_Rate", "Median_Rent_k", "Pct_65_Plus", "LIHEAPxPoverty", "LIHEAPxRent", "Demo_Imputed"]

HISTORY = {
    "CalFresh_Dollars": ["CalFresh_lag1", "CalFresh_yoy_change_lag1"],
    "FoodBank_Pounds": ["FoodBank_lag1", "FoodBank_yoy_change_lag1", "FoodBank_lag1_missing", "Pct_Single_Parent_HH"],
}

BOOLEAN = ["Demo_Imputed", "FoodBank_lag1_missing"]
LOG_DOLLARS = ["CalFresh_lag1", "FoodBank_lag1"]

MIN_TRAIN_MONTHS = 11   # first interval fold trains on Feb-Dec 2023, as in the notebooks

#build linear regression pipeline
def linear_pipeline(features, alpha):
    log_cols = [c for c in features if c in LOG_DOLLARS]
    bool_cols = [c for c in features if c in BOOLEAN]
    num_cols = [c for c in features if c not in log_cols + bool_cols]
    pre = ColumnTransformer([
        ("log", Pipeline([("log1p", FunctionTransformer(np.log1p, feature_names_out="one-to-one")),
                          ("scale", StandardScaler())]),
                          log_cols),
                          ("num", StandardScaler(), num_cols),
                          ("bool", "passthrough", bool_cols),
    ])
    return Pipeline([("preprocessor", pre), ("model", HuberRegressor(alpha=alpha, epsilon=1.1, max_iter=2000))])

#return the best model per target by CV RMSE (log), without policy indicators being included 
MODELS = {
    "CalFresh_Dollars": dict(name="Linear Regression", make=lambda f: linear_pipeline(f, alpha=1.0)),
    "FoodBank_Pounds": dict(name="Linear Regression", make=lambda f: linear_pipeline(f, alpha=0.01)),
}

def model_rows(feats, targets):
    rows = feats[(feats["LIHEAP_lag1_observed"] == 1)].dropna(subset=[targets])
    features = [c for c in CORE + HISTORY[targets] if rows[c].nunique() > 1]
    return rows, features

def interval_half_width(rows, features, make, target, level=0.90):
    """Split-conformal width: 90th percentile of [log residual] from expanding-window folds."""
    months = sorted(rows["Month_Year"].unique())
    resid= []
    for i in range(MIN_TRAIN_MONTHS, len(months)):
        tr, va = rows[rows["Month_Year"].isin(months[:i])], rows[rows["Month_Year"] == months[i]]
        m = make(features).fit(tr[features].astype(float), np.log1p(tr[target]))
        resid.append(np.log1p(va[target]) - m.predict(va[features].astype(float)))
    return float(np.quantile(np.abs(np.concatenate(resid)), level))

def main():
    feats = pd.read_csv(DATA_PATH, dtype={"Zip Code": str})
    bundle = {}
    for target, spec in MODELS.items():
        rows, features = model_rows(feats, target)
        model = spec["make"](features).fit(rows[features].astype(float), np.log1p(rows[target]))
        q = interval_half_width(rows, features, spec["make"], target)
        bundle[target] = {
            "model": model,
            "model_name": spec["name"],
            "features": features,
            "half_width_log": q,
            "months": sorted(rows["Month_Year"].unique()),
        }
        print(f"{target}: {spec['name']} | {len(features)} features | {len(rows)} rows | "
              f"90% interval {np.exp(-q):.2f}x to {np.exp(q):.2f}x")
    OUT.parent.mkdir(exist_ok=True)
    joblib.dump(bundle, OUT)
    print(f"Saved {OUT}")


if __name__ == "__main__":
    main()
