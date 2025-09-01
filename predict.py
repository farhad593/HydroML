#!/usr/bin/env python3
import pandas as pd
import numpy as np
import joblib
from pandas.tseries.offsets import MonthEnd, QuarterEnd, YearEnd

# ──────────────────────────────────────────────────
# CONFIGURATION (edit these)
# ──────────────────────────────────────────────────
MODEL_IN = "water_rf_model.joblib"
HORIZON  = 36       # number of future periods to predict
OUT_CSV  = "forecast.csv"
# ──────────────────────────────────────────────────

DELTAS = {"M": MonthEnd(1), "Q": QuarterEnd(1), "A": YearEnd(1)}

def main():
    # 1. Load model + metadata
    data = joblib.load(MODEL_IN)
    model         = data["model"]
    FREQ          = data["freq"]
    LAGS          = data["lags"]
    feature_names = data["feature_names"]
    code          = data["freq_code"]

    # 2. Load historical data
    hist_csv = f"averaged_{FREQ}_water.csv"
    df_hist = pd.read_csv(hist_csv, parse_dates=["date"])
    df_hist.set_index("date", inplace=True)

    history = df_hist["water_fraction"].tolist()
    last_date = df_hist.index[-1]

    # 3. Iterative forecasting
    preds, dates = [], []
    for _ in range(HORIZON):
        next_date = last_date + DELTAS[code]
        dates.append(next_date)

        # Build next-feature dict
        feat = {}
        for lag in range(1, LAGS + 1):
            feat[f"lag_{lag}"] = history[-lag]
        feat["time_idx"] = len(history)

        # Cyclical
        cycles = {"M":12, "Q":4, "A":1}[code]
        if code == "M":
            val = next_date.month
        elif code == "Q":
            val = next_date.quarter
        else:
            val = 1
        feat["cycle_sin"] = np.sin(2 * np.pi * val / cycles)
        feat["cycle_cos"] = np.cos(2 * np.pi * val / cycles)

        Xnext = pd.DataFrame([feat], columns=feature_names)
        ypred = model.predict(Xnext)[0]
        preds.append(ypred)

        history.append(ypred)
        last_date = next_date

    # 4. Save forecast
    out = pd.DataFrame({"date": dates, "predicted_water_fraction": preds})
    out.to_csv(OUT_CSV, index=False)
    print(f"Saved {HORIZON}‐period forecast to: {OUT_CSV}")


if __name__ == "__main__":
    main()
