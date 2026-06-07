import streamlit as st
import pandas as pd
import firebase_admin
from firebase_admin import credentials, db
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
import time
import joblib
import os

# Firebase configuration
firebase_config = {
    "apiKey": "AIzaSyCOu7_ULohX8gf39gOpcnLyXULgOYfsJTU",
    "authDomain": "iot-smarthome-ed4f0.firebaseapp.com",
    "databaseURL": "https://iot-smarthome-ed4f0-default-rtdb.asia-southeast1.firebasedatabase.app",
    "projectId": "iot-smarthome-ed4f0",
    "storageBucket": "iot-smarthome-ed4f0.firebasestorage.app",
    "messagingSenderId": "941138407689",
    "appId": "1:941138407689:web:c59b964f35e228119023d8",
    "measurementId": "G-VXN3GK0PC2"
}

# Initialize Firebase
@st.cache_resource
def init_firebase():
    try:
        firebase_admin.get_app()
    except ValueError:
        # Firebase app not initialized yet
        cred = credentials.Certificate({
            "type": "service_account",
            "project_id": firebase_config["projectId"],
            "private_key_id": st.secrets.get("firebase_private_key_id", ""),
            "private_key": st.secrets.get("firebase_private_key", "").replace("\\n", "\n"),
            "client_email": st.secrets.get("firebase_client_email", ""),
            "client_id": st.secrets.get("firebase_client_id", ""),
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_x509_cert_url": st.secrets.get("firebase_client_x509_cert_url", "")
        })
        firebase_admin.initialize_app(cred, {
            "databaseURL": firebase_config["databaseURL"]
        })

# Fetch data from Firebase (Real-time, no caching)
def fetch_firebase_data():
    try:
        init_firebase()
        ref = db.reference("hafiz")
        data = ref.get()
        return data
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return None

# Load ML model for predictions
@st.cache_resource
def load_model():
    model_path = "model.pkl"
    if os.path.exists(model_path):
        try:
            model = joblib.load(model_path)
            return model
        except Exception as e:
            st.warning(f"Error loading model: {e}")
            return None
    else:
        st.warning("⚠️ model.pkl not found. Please upload the trained model file to the project directory.")
        return None

# Make predictions using real-time data
def make_predictions(data):
    model = load_model()
    if model is None:
        return None
    
    try:
        if "realtime" not in data or "solarcell" not in data["realtime"] or "dht22" not in data["realtime"]:
            return None
        
        solarcell = data["realtime"]["solarcell"]
        dht22 = data["realtime"]["dht22"]
        
        # Prepare input data matching the model's expected columns
        # 'Tegangan_V', 'Arus_A', 'Daya_W', 'Suhu_C', 'Kelembaban_pct'
        input_data = pd.DataFrame({
            'Tegangan_V': [float(solarcell.get('voltage', 0) or 0)],
            'Arus_A': [float(solarcell.get('current', 0) or 0)],
            'Daya_W': [float(solarcell.get('power', 0) or 0)],
            'Suhu_C': [float(dht22.get('temperature', 0) or 0)],
            'Kelembaban_pct': [float(dht22.get('humidity', 0) or 0)]
        })
        
        # Make predictions
        prediction = model.predict(input_data)
        return prediction[0] if len(prediction) > 0 else None
    except Exception as e:
        st.error(f"Error making prediction: {e}")
        return None

# Page configuration
st.set_page_config(
    page_title="Solar Cell Dashboard",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("☀️ Solar Cell Monitoring Dashboard")
st.markdown("Real-time monitoring of solar cell power generation system")

# Sidebar controls for real-time refresh
st.sidebar.subheader("⚙️ Dashboard Settings")
refresh_interval = st.sidebar.slider(
    "Auto-refresh interval (seconds)",
    min_value=1,
    max_value=60,
    value=3,
    help="Set to 0 to disable auto-refresh"
)

col1, col2 = st.sidebar.columns(2)
with col1:
    if st.button("🔄 Refresh Now", use_container_width=True):
        st.rerun()

with col2:
    if st.button("⏸️ Pause", use_container_width=True):
        st.sidebar.info("Refresh paused. Click 'Refresh Now' to update data.")

# Initialize session state for auto-refresh
if "last_update" not in st.session_state:
    st.session_state.last_update = time.time()

# Auto-refresh logic
if refresh_interval > 0:
    current_time = time.time()
    if current_time - st.session_state.last_update >= refresh_interval:
        st.session_state.last_update = current_time
        st.rerun()

# Fetch data
data = fetch_firebase_data()

# Display last update time
last_update_col1, last_update_col2 = st.sidebar.columns([2, 1])
with last_update_col1:
    st.sidebar.caption(f"Last update: {datetime.now().strftime('%H:%M:%S')}")
with last_update_col2:
    if refresh_interval > 0:
        st.sidebar.caption(f"(Auto: {refresh_interval}s)")

if data is None:
    st.error("Unable to connect to Firebase. Please check your credentials.")
else:
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["Real-time Metrics", "Daily History", "Analytics", "Predictions"])
    
    with tab1:
        st.subheader("Current Status")
        
        if "realtime" in data:
            realtime = data["realtime"]
            
            col1, col2, col3, col4 = st.columns(4)
            
            # Solar Cell Metrics
            if "solarcell" in realtime:
                sc = realtime["solarcell"]
                with col1:
                    st.metric(
                        "Solar Voltage",
                        f"{sc.get('voltage', 'N/A')} V",
                        delta=None
                    )
                with col2:
                    st.metric(
                        "Solar Current",
                        f"{sc.get('current', 'N/A')} A",
                        delta=None
                    )
                with col3:
                    st.metric(
                        "Solar Power",
                        f"{sc.get('power', 'N/A')} W",
                        delta=None
                    )
                with col4:
                    st.metric(
                        "Energy Generated",
                        f"{sc.get('energy_kwh', 'N/A')} kWh",
                        delta=None
                    )
            
            # Battery Metrics
            st.subheader("Battery Status")
            col1, col2, col3 = st.columns(3)
            
            if "battery" in realtime:
                bat = realtime["battery"]
                with col1:
                    st.metric(
                        "Battery Voltage",
                        f"{bat.get('voltage', 'N/A')} V",
                        delta=None
                    )
                with col2:
                    st.metric(
                        "Battery Current",
                        f"{bat.get('current', 'N/A')} A",
                        delta=None
                    )
                with col3:
                    st.metric(
                        "Battery Power",
                        f"{bat.get('power', 'N/A')} W",
                        delta=None
                    )
            
            # Environment Metrics
            st.subheader("Environmental Conditions")
            col1, col2 = st.columns(2)
            
            if "dht22" in realtime:
                dht = realtime["dht22"]
                with col1:
                    st.metric(
                        "Temperature",
                        f"{dht.get('temperature', 'N/A')} °C",
                        delta=None
                    )
                with col2:
                    st.metric(
                        "Humidity",
                        f"{dht.get('humidity', 'N/A')} %",
                        delta=None
                    )
    
    with tab2:
        st.subheader("Daily History")
        
        if "daily_history" in data:
            history = data["daily_history"]
            
            # Convert to DataFrame
            df_data = []
            for date, metrics in history.items():
                df_data.append({
                    "Tanggal": date,
                    "Jam": metrics.get("jam", datetime.now().strftime("%H:%M:%S")),
                    "Rata-rata Daya (W)": float(metrics.get("avg_power", 0)),
                    "Energi (Wh)": float(metrics.get("energy", 0)),
                    "Tegangan Puncak (V)": float(metrics.get("peak_voltage", 0))
                })
            
            df = pd.DataFrame(df_data).sort_values("Tanggal")
            
            # Display table with timestamps
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            # Show last logged time
            if len(df) > 0:
                st.caption(f"⏰ Jam terakhir: {df.iloc[-1]['Jam']}")
            
            # Charts
            col1, col2 = st.columns(2)
            
            with col1:
                fig_power = px.line(
                    df,
                    x="Tanggal",
                    y="Rata-rata Daya (W)",
                    title="Average Power Over Time",
                    markers=True
                )
                fig_power.update_layout(hovermode="x unified")
                st.plotly_chart(fig_power, use_container_width=True)
            
            with col2:
                fig_energy = px.bar(
                    df,
                    x="Tanggal",
                    y="Energi (Wh)",
                    title="Daily Energy Generation",
                    color="Energi (Wh)",
                    color_continuous_scale="Viridis"
                )
                st.plotly_chart(fig_energy, use_container_width=True)
            
            # Voltage chart
            fig_voltage = px.line(
                df,
                x="Tanggal",
                y="Tegangan Puncak (V)",
                title="Peak Voltage Over Time",
                markers=True
            )
            fig_voltage.update_layout(hovermode="x unified")
            st.plotly_chart(fig_voltage, use_container_width=True)
    
    with tab3:
        st.subheader("Energy Analytics")
        
        if "daily_history" in data:
            history = data["daily_history"]
            
            # Convert to DataFrame
            df_data = []
            for date, metrics in history.items():
                df_data.append({
                    "Tanggal": date,
                    "Jam": metrics.get("jam", datetime.now().strftime("%H:%M:%S")),
                    "Rata-rata Daya (W)": float(metrics.get("avg_power", 0)),
                    "Energi (Wh)": float(metrics.get("energy", 0)),
                    "Tegangan Puncak (V)": float(metrics.get("peak_voltage", 0))
                })
            
            df = pd.DataFrame(df_data).sort_values("Tanggal")
            
            # Display data with timestamps
            st.subheader("📊 Data Logging")
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            # Statistics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                avg_power = df["Rata-rata Daya (W)"].mean()
                st.metric("Average Power", f"{avg_power:.2f} W")
            
            with col2:
                total_energy = df["Energi (Wh)"].sum()
                st.metric("Total Energy", f"{total_energy:.2f} Wh")
            
            with col3:
                max_voltage = df["Tegangan Puncak (V)"].max()
                st.metric("Max Voltage", f"{max_voltage:.2f} V")
            
            with col4:
                days_count = len(df)
                st.metric("Days Tracked", f"{days_count}")
            
            # Combined analysis chart
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=df["Tanggal"],
                y=df["Rata-rata Daya (W)"],
                name="Rata-rata Daya (W)",
                yaxis="y",
                line=dict(color="orange"),
                hovertext=df["Jam"]
            ))
            
            fig.add_trace(go.Bar(
                x=df["Tanggal"],
                y=df["Energi (Wh)"],
                name="Energi (Wh)",
                yaxis="y2",
                opacity=0.5,
                marker=dict(color="blue")
            ))
            
            fig.update_layout(
                title="Power vs Energy Generation",
                xaxis=dict(title="Tanggal / Date"),
                yaxis=dict(title="Rata-rata Daya (W)", titlefont=dict(color="orange")),
                yaxis2=dict(
                    title="Energi (Wh)",
                    titlefont=dict(color="blue"),
                    overlaying="y",
                    side="right"
                ),
                hovermode="x unified"
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        st.subheader("🤖 Solar Cell Condition Prediction")
        
        model = load_model()
        
        if model is None:
            st.error("⚠️ Prediction model not found. Please upload model.pkl to the project directory.")
            st.info("""
            **How to set up predictions:**
            1. Save your trained model as `model.pkl` in the project directory
            2. The model should accept these input features:
               - Tegangan_V (Voltage in Volts)
               - Arus_A (Current in Amperes)
               - Daya_W (Power in Watts)
               - Suhu_C (Temperature in Celsius)
               - Kelembaban_pct (Humidity in Percentage)
            3. Refresh the page to load the model
            """)
        else:
            st.success("✅ Model loaded successfully!")
            
            # Make prediction with current real-time data
            prediction = make_predictions(data)
            
            if prediction is not None:
                # Display current input values
                st.subheader("Current Input Values")
                col1, col2, col3 = st.columns(3)
                
                if "realtime" in data:
                    realtime = data["realtime"]
                    if "solarcell" in realtime:
                        sc = realtime["solarcell"]
                        with col1:
                            st.metric("Voltage (V)", sc.get('voltage', 'N/A'))
                        with col2:
                            st.metric("Current (A)", sc.get('current', 'N/A'))
                        with col3:
                            st.metric("Power (W)", sc.get('power', 'N/A'))
                    
                    if "dht22" in realtime:
                        dht = realtime["dht22"]
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Temperature (°C)", dht.get('temperature', 'N/A'))
                        with col2:
                            st.metric("Humidity (%)", dht.get('humidity', 'N/A'))
                
                # Display prediction result
                st.divider()
                st.subheader("Prediction Result")
                
                # Create a nice prediction display
                pred_col1, pred_col2 = st.columns([1, 2])
                
                with pred_col1:
                    # Interpret prediction (assuming it's a classification or condition score)
                    try:
                        pred_value = float(prediction)
                        if isinstance(prediction, (int, float)):
                            # Display as metric if it's a numeric value
                            st.metric(
                                "Solar Cell Condition Score",
                                f"{pred_value:.2f}",
                                delta=None
                            )
                        else:
                            st.write(f"**Prediction:** {prediction}")
                    except:
                        st.write(f"**Prediction:** {prediction}")
                
                with pred_col2:
                    # Create prediction visualization
                    try:
                        pred_float = float(prediction)
                        # Assuming prediction is between 0-1 or 0-100
                        # Adjust based on your model's output
                        if pred_float <= 1:
                            condition = "Optimal" if pred_float >= 0.7 else "Normal" if pred_float >= 0.4 else "Poor"
                            percentage = pred_float * 100
                        else:
                            percentage = min(pred_float, 100)
                            condition = "Optimal" if percentage >= 70 else "Normal" if percentage >= 40 else "Poor"
                        
                        # Color based on condition
                        if condition == "Optimal":
                            color = "green"
                            icon = "✅"
                        elif condition == "Normal":
                            color = "orange"
                            icon = "⚠️"
                        else:
                            color = "red"
                            icon = "❌"
                        
                        st.markdown(f"""
                        <div style='padding: 20px; border-radius: 10px; background-color: {color}; color: white; text-align: center;'>
                            <h3>{icon} {condition}</h3>
                            <p>Efficiency: {percentage:.1f}%</p>
                        </div>
                        """, unsafe_allow_html=True)
                    except:
                        pass
                
                # Prediction details with timestamp
                st.divider()
                st.subheader("Prediction Details")
                current_time = datetime.now()
                st.json({
                    "prediction_value": str(prediction),
                    "jam": current_time.strftime("%H:%M:%S"),
                    "model_type": "Solar Cell Condition Classifier"
                })
                
                # Information box
                st.info("""
                💡 **What does this prediction mean?**
                
                This prediction uses a machine learning model trained on solar cell performance data.
                It analyzes current operational parameters (voltage, current, power, temperature, and humidity)
                to predict the solar cell's condition and efficiency status.
                
                The model helps identify optimal conditions and potential issues in real-time.
                """)
            else:
                st.warning("Unable to make prediction. Check if real-time data is available.")
                st.info("Make sure your Firebase database has real-time data at the /hafiz path.")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center'>
    <small>Last updated: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</small>
</div>
""", unsafe_allow_html=True)
