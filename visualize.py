import pandas as pd
import matplotlib.pyplot as plt

# 1. Load your CSV
df = pd.read_csv("averaged_monthly_water.csv", parse_dates=["date"])

# 2. Plot
plt.figure()
plt.plot(df["date"], df["water_fraction"], marker="o")
plt.xlabel("Date")
plt.ylabel("Water Fraction (NDWI > 0.3)")
plt.title("Masuria Water Extent Time Series for last 60 months")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
