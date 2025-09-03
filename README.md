# HydroML: Hydrological Change Detection and Forecasting

This project detects and forecasts surface water changes in the Masuria Lake District using Sentinel-2 imagery and machine learning techniques. The workflow includes data retrieval, preprocessing, visualization, and predictive modeling.

## Prerequisites

1. **Install Python**  
   Download and install Python from [python.org/downloads](https://www.python.org/downloads/)

2. **Install Dependencies**  
   Open your project directory in a terminal and run:

   ```bash
   pip install -r requirements.txt
   ```

---

## Usage

Follow these steps in order:

### 1. Fetch Preprocessed NDWI Data

Run the following command to download and compute NDWI from SentinelHub Process API. The data will be saved into a CSV file named `water_extent_timeseries.csv`.

```bash
python main.py
```

---

### 2. Aggregate Data

Filter and average the raw data into three different time resolutions: monthly, quarterly, and yearly.

```bash
python average_data.py
```

---

### 3. Visualize the Data (Optional)

- To visualize the raw NDWI data:

  ```bash
  python visualize.py
  ```

- To visualize the aggregated (filtered) data:

  ```bash
  python visualize_avg.py
  ```

---

### 4. Train the Machine Learning Model

Train a model (e.g., Random Forest) on the aggregated data:

```bash
python train.py
```

> 💡 You can modify variables inside `train.py` to choose whether to train on monthly, quarterly, or yearly data.

---

### 5. Forecast Future Water Extent

Make predictions for future time blocks using the trained model:

```bash
python predict.py
```

> 📌 Example: If you trained the model on monthly data, set `HORIZON = 36` in `predict.py` to forecast for the next 36 months.

---
You can view the predictions by running
```bash
python forecast_visualize.py
```
## Project Structure

```bash
├── main.py               # Downloads and preprocesses NDWI data
├── average_data.py       # Aggregates and filters the data
├── visualize.py          # Plots raw data (optional)
├── visualize_avg.py      # Plots aggregated data (optional)
├── train.py              # Trains the ML model
├── predict.py            # Makes future predictions
├── water_extent_timeseries.csv  # Output CSV from main.py
├── requirements.txt      # Python dependencies
```

---

## Notes

- Make sure you have valid credentials/config for accessing SentinelHub.
- Aggregation thresholds (e.g., min days per month) are set in `average_data.py`.
- The final model currently uses Random Forest, but you can experiment with other regressors.

---

## Authors

This project was ceated by Farhad Sulaymanli, Muzwanele wanele Ncube and Tarek Ammar. Our joint technical report is under Reports/hydroml.pdf. Our individual reports are
under Reports/ abbreviation of our names (FS, MN and TA) .pdf

The final presentation is also under Reports/PresentationHydroMl.pptx
