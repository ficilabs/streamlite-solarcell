# Setup Guide for Solar Cell Dashboard

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Firebase Credentials
1. Go to [Firebase Console](https://console.firebase.google.com)
2. Select your project: **iot-smarthome-ed4f0**
3. Click the gear icon → **Project Settings**
4. Go to **Service Accounts** tab
5. Click **Generate New Private Key**
6. A JSON file will download with your credentials

### 3. Add Credentials to Streamlit
Create `.streamlit/secrets.toml` (copy from `.streamlit/secrets.toml.example`):

```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

Edit `.streamlit/secrets.toml` and fill in the values from your Firebase JSON:
- `firebase_private_key_id`: `"private_key_id"` from JSON
- `firebase_private_key`: `"private_key"` from JSON (with escaped newlines)
- `firebase_client_email`: `"client_email"` from JSON
- `firebase_client_id`: `"client_id"` from JSON
- `firebase_client_x509_cert_url`: `"client_x509_cert_url"` from JSON

### 4. Run the Dashboard
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## Important Notes

⚠️ **Never commit `.streamlit/secrets.toml`** - it contains sensitive credentials!

✅ **The `.gitignore` file already excludes it**

## Dashboard Features

- **Real-time Metrics Tab**: View current solar cell, battery, and environmental data
- **Daily History Tab**: See historical trends with interactive charts
- **Analytics Tab**: Get summary statistics and combined analysis

## Troubleshooting

### "Error fetching data"
- Check your `.streamlit/secrets.toml` file
- Ensure all Firebase credentials are correctly filled
- Verify your Firebase database URL is correct

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt --upgrade
```

### Data not updating
- Default cache is 60 seconds. Click the refresh button or wait 60 seconds
- Check your Firebase Realtime Database has data at the `hafiz` path

## Firebase Database Path

Your app reads from: `/hafiz` in the Realtime Database

Expected data structure:
```
/hafiz
  ├── realtime/
  │   ├── solarcell/ (voltage, current, power, energy_kwh)
  │   ├── battery/ (voltage, current, power)
  │   └── dht11/ (temperature, humidity)
  └── daily_history/
      ├── 2026-05-15/ (avg_power, energy, peak_voltage)
      └── ...
```

## Customization

Edit `app.py` to:
- Change colors and theme (see `st.set_page_config()`)
- Add more metrics or charts
- Adjust cache duration in `@st.cache_data(ttl=60)`
- Modify the layout and order of tabs

## Support

For issues with:
- **Streamlit**: https://docs.streamlit.io
- **Firebase**: https://firebase.google.com/docs
- **Plotly**: https://plotly.com/python/
