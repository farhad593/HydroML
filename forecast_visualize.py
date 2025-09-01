import pandas as pd
import matplotlib.pyplot as plt


forecast   = pd.read_csv("forecast.csv",   parse_dates=["date"])

plt.figure()
plt.plot(forecast["date"], forecast["predicted_water_fraction"], marker="o")
plt.xlabel("Date")
plt.ylabel("Water Fraction (NDWI > 0.3)")
plt.title("Masuria Water Prediction")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
