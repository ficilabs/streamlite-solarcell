# Streamlit Solar Cell Dashboard

A real-time monitoring dashboard for solar cell power generation systems using Streamlit and Firebase.

## Features

- **Real-time Metrics**: Display current voltage, current, power, and energy from solar cells
- **Battery Status**: Monitor battery voltage, current, and power
- **Environmental Conditions**: Track temperature and humidity from DHT11 sensor
- **Daily History**: View historical data with trends and charts
- **Energy Analytics**: Comprehensive analysis of power generation patterns

## Prerequisites

- Python 3.8+
- Firebase project with Realtime Database access

## Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd streamlite-solarcell
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up Firebase credentials**:

Create a `.streamlit/secrets.toml` file with your Firebase service account credentials:

```toml
firebase_private_key_id = "your_private_key_id"
firebase_private_key = "your_private_key"
firebase_client_email = "your_client_email"
firebase_client_id = "your_client_id"
firebase_client_x509_cert_url = "your_cert_url"
```

To get these credentials:
- Go to Firebase Console → Project Settings
- Click "Service Accounts" tab
- Click "Generate New Private Key"
- Copy the JSON values to your secrets file

## Running the Dashboard

```bash
streamlit run app.py
```

The dashboard will open at `http://localhost:8501`

## Dashboard Tabs

### 1. Real-time Metrics
- Current solar cell readings (voltage, current, power, energy)
- Battery status information
- Environmental data (temperature, humidity)

### 2. Daily History
- Table view of historical data by date
- Average power trend chart
- Daily energy generation bar chart
- Peak voltage timeline

### 3. Analytics
- Statistical summary (average power, total energy, max voltage, days tracked)
- Combined power vs energy analysis

## Firebase Data Structure

The app expects data in the following structure:

```json
{
  "realtime": {
    "solarcell": {
      "voltage": "5.2",
      "current": "2.5",
      "power": "13",
      "energy_kwh": "10.5"
    },
    "battery": {
      "voltage": "4.8",
      "current": "1.2",
      "power": "5.7"
    },
    "dht11": {
      "temperature": "28.5",
      "humidity": "65"
    }
  },
  "daily_history": {
    "2026-05-15": {
      "avg_power": "30.8",
      "energy": "200.0",
      "peak_voltage": "4.9"
    }
  }
}
```

## Configuration

Edit `app.py` to modify:
- Firebase project configuration
- Chart styling and colors
- Metric precision and units
- Cache duration (default 60 seconds)

## Troubleshooting

**Firebase Connection Error**: Ensure your service account credentials are correctly set in `.streamlit/secrets.toml`

**Data Not Updating**: Check cache TTL in the `fetch_firebase_data()` function (default: 60 seconds)

**Import Errors**: Reinstall requirements with `pip install -r requirements.txt --upgrade`

## License

MIT

## Author

Created for IoT Smart Home Solar Cell Monitoring System