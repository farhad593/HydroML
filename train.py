#!/usr/bin/env python3
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import joblib

# ──────────────────────────────────────────────────
# CONFIGURATION (edit these)
# ──────────────────────────────────────────────────
FREQ      = "monthly"             # "monthly", "quarterly" or "yearly"
LAGS      = 6                    # desired number of lag periods
TEST_SIZE = 0.2                  # fraction for validation (ignored if too few samples)
MODEL_OUT = "water_rf_model.joblib"
# ──────────────────────────────────────────────────

# Map freq to pandas code and cycle length
FREQ_MAP = {
    "monthly":   {"code": "M", "cycles": 12},
    "quarterly": {"code": "Q", "cycles": 4},
    "yearly":    {"code": "A", "cycles": 1},
}


def build_features(df, lags):
    # Create lag features
    for lag in range(1, lags + 1):
        df[f"lag_{lag}"] = df["water_fraction"].shift(lag)

    # Trend index
    df["time_idx"] = np.arange(len(df))

    # Cyclical time features
    cycles = FREQ_MAP[FREQ]["cycles"]
    if FREQ == "monthly":
        vals = df.index.month
    elif FREQ == "quarterly":
        vals = df.index.quarter
    else:  # yearly
        vals = np.ones(len(df))
    df["cycle_sin"] = np.sin(2 * np.pi * vals / cycles)
    df["cycle_cos"] = np.cos(2 * np.pi * vals / cycles)

    df.dropna(inplace=True)
    X = df.drop(columns=["water_fraction"])
    y = df["water_fraction"]
    return X, y


def main():
    # 1. Load aggregated CSV
    csv_file = f"averaged_{FREQ}_water.csv"
    df = pd.read_csv(csv_file, parse_dates=["date"])
    df.set_index("date", inplace=True)

    # 2. Adjust lags if too many
    n_samples = len(df)
    max_lags = n_samples - 1
    actual_lags = min(LAGS, max_lags)
    if actual_lags < LAGS:
        print(f"WARNING: Only {n_samples} samples; reducing LAGS from {LAGS} to {actual_lags}")
    if actual_lags < 1:
        raise ValueError("Not enough data points to create any lag features.")

    # 3. Build features & target
    X, y = build_features(df.copy(), actual_lags)

    # 4. Train/test split if possible
    if len(X) >= 2:
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=TEST_SIZE, shuffle=False
        )
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        score = model.score(X_val, y_val)
        print(f"Validation R² for {FREQ}: {score:.3f}")
    else:
        print(f"Only one sample after feature creation; training on full data")
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X, y)

    # 5. Save model + metadata
    metadata = {
        "model": model,
        "freq": FREQ,
        "lags": actual_lags,
        "feature_names": list(X.columns),
        "freq_code": FREQ_MAP[FREQ]["code"]
    }
    joblib.dump(metadata, MODEL_OUT)
    print(f"Saved model+metadata to: {MODEL_OUT}")


if __name__ == "__main__":
    main()
