# How to Use ML Model Predictions

## Setup Model File

1. **Place your trained model** as `model.pkl` in the project root directory:
   ```
   streamlite-solarcell/
   ├── app.py
   ├── model.pkl          ← Your trained model here
   ├── requirements.txt
   └── ...
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the dashboard**:
   ```bash
   streamlit run app.py
   ```

## Model Requirements

Your `model.pkl` must be a trained scikit-learn model (or compatible) that accepts a pandas DataFrame with these **exact column names**:

```python
['Tegangan_V', 'Arus_A', 'Daya_W', 'Suhu_C', 'Kelembaban_pct']
```

| Column | Description | Unit |
|--------|-------------|------|
| `Tegangan_V` | Solar cell voltage | Volts (V) |
| `Arus_A` | Solar cell current | Amperes (A) |
| `Daya_W` | Solar cell power | Watts (W) |
| `Suhu_C` | Ambient temperature | Celsius (°C) |
| `Kelembaban_pct` | Relative humidity | Percentage (%) |

## Example: Training & Saving Your Model

```python
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier

# Load your training data
X = pd.DataFrame({
    'Tegangan_V': [...],
    'Arus_A': [...],
    'Daya_W': [...],
    'Suhu_C': [...],
    'Kelembaban_pct': [...]
})
y = [...]  # Your target labels/values

# Train the model
model = RandomForestClassifier()
model.fit(X, y)

# Save the model
joblib.dump(model, 'model.pkl')
print("Model saved as model.pkl")
```

## How Predictions Work

1. **Real-time Data Fetch**: The dashboard pulls current solar cell data from Firebase
2. **Feature Extraction**: Voltage, current, power, temperature, and humidity are extracted
3. **Model Inference**: These values are fed to your trained model
4. **Result Display**: 
   - Numeric prediction score
   - Condition status (Optimal/Normal/Poor)
   - Efficiency percentage
   - Timestamp of prediction

## Dashboard Predictions Tab

The **"Predictions"** tab displays:

### Current Input Values
- Voltage (V)
- Current (A)
- Power (W)
- Temperature (°C)
- Humidity (%)

### Prediction Result
- **Prediction Score**: Numeric output from your model
- **Condition Status**: Visual indicator (✅ Optimal / ⚠️ Normal / ❌ Poor)
- **Efficiency**: Percentage visualization

### Auto-Update
- Predictions update automatically based on the dashboard's refresh interval
- Adjust refresh rate in sidebar (1-60 seconds)

## Supported Model Types

The dashboard works with any scikit-learn compatible model:
- RandomForest
- Gradient Boosting
- SVM
- Neural Networks (if saved with joblib)
- Any custom model with `predict()` method

## Troubleshooting

**Problem**: "Prediction model not found"
- **Solution**: Ensure `model.pkl` is in the project root directory

**Problem**: "Error making prediction"
- **Solution**: Check that model input features match exactly:
  - Column names must be exact: `Tegangan_V`, `Arus_A`, `Daya_W`, `Suhu_C`, `Kelembaban_pct`
  - Ensure your model outputs numeric predictions

**Problem**: Prediction values seem wrong
- **Solution**: Check if your real-time data from Firebase is valid
- Click "🔄 Refresh Now" to get latest data

## Example Prediction Scenarios

### Optimal Condition (Efficiency > 70%)
```
✅ Optimal
Efficiency: 85.5%
```
Solar cell is operating at peak performance.

### Normal Condition (40-70% Efficiency)
```
⚠️ Normal
Efficiency: 55.2%
```
Solar cell is functioning normally but may benefit from optimization.

### Poor Condition (< 40% Efficiency)
```
❌ Poor
Efficiency: 25.1%
```
Solar cell performance is degraded, investigate potential issues.

## Advanced: Custom Model Output Interpretation

If your model outputs different formats:

Edit the prediction interpretation section in `app.py` (around line 400) to handle:
- String classifications ("Good", "Bad", "Critical")
- Multi-class predictions
- Regression values
- Probabilities

Example for string output:
```python
if prediction == "Optimal":
    st.success("✅ Solar cell condition is optimal!")
elif prediction == "Warning":
    st.warning("⚠️ Solar cell needs attention")
else:
    st.error("❌ Solar cell condition is critical")
```
