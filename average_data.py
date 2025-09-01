import pandas as pd

# 1. Load the raw daily CSV and parse dates
df = pd.read_csv("water_extent_timeseries.csv", parse_dates=["date"])

# 2. Filter out all rows where water_fraction == 0
df_filtered = df[df["water_fraction"] != 0].copy()

# (Optional) save the filtered daily series
df_filtered.to_csv("water_extent_filtered.csv", index=False)
print("Saved filtered daily series to water_extent_filtered.csv")

# 3. Prepare for resampling: set 'date' as the index
df_filtered.set_index("date", inplace=True)

# 4. Compute monthly averages (over non-zero days only)
monthly = df_filtered.resample("M").mean().reset_index()
monthly.to_csv("averaged_monthly_water.csv", index=False)
print("Saved averaged_monthly_water.csv")

# 5. Compute quarterly averages
quarterly = df_filtered.resample("Q").mean().reset_index()
quarterly.to_csv("averaged_quarterly_water.csv", index=False)
print("Saved averaged_quarterly_water.csv")

# 6. Compute yearly averages
yearly = df_filtered.resample("A").mean().reset_index()
yearly.to_csv("averaged_yearly_water.csv", index=False)
print("Saved averaged_yearly_water.csv")
