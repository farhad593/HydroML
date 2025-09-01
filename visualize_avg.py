import pandas as pd
import matplotlib.pyplot as plt

# Load the three CSVs
monthly   = pd.read_csv("averaged_monthly_water.csv",   parse_dates=["date"])
quarterly = pd.read_csv("averaged_quarterly_water.csv", parse_dates=["date"])
yearly    = pd.read_csv("averaged_yearly_water.csv",    parse_dates=["date"])

# Create a single figure with three subplots
fig, axes = plt.subplots(3, 1, figsize=(12, 12), sharex=False)

# 1. Monthly
axes[0].plot(monthly["date"], monthly["water_fraction"], marker="o", linestyle="-")
axes[0].set_title("Monthly Average Water Fraction")
axes[0].set_ylabel("Water Fraction")
axes[0].grid(True)

# 2. Quarterly
axes[1].plot(quarterly["date"], quarterly["water_fraction"], marker="s", linestyle="--")
axes[1].set_title("Quarterly Average Water Fraction")
axes[1].set_ylabel("Water Fraction")
axes[1].grid(True)

# 3. Yearly
axes[2].plot(yearly["date"], yearly["water_fraction"], marker="^", linestyle=":")
axes[2].set_title("Yearly Average Water Fraction")
axes[2].set_ylabel("Water Fraction")
axes[2].set_xlabel("Date")
axes[2].grid(True)

# Improve layout
plt.tight_layout()
plt.show()
