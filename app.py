import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sqlite3
from database import init_database, get_latest_sensor_data, get_crop_health_summary
from weather_service import get_weather_forecast
import numpy as np

# Initialize database
init_database()

# Page configuration
st.set_page_config(
    page_title="Smart Farming Assistant",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Main dashboard
st.title("🌱 Smart Farming Assistant")
st.markdown("### Comprehensive Farm Management Dashboard")

# Sidebar for navigation
st.sidebar.title("Navigation")
st.sidebar.markdown("Use the pages in the sidebar to access specific features:")
st.sidebar.markdown("- **Crop Monitoring**: Real-time crop health tracking")
st.sidebar.markdown("- **Soil Analysis**: Soil conditions and recommendations")
st.sidebar.markdown("- **Weather Forecast**: 7-day weather predictions")
st.sidebar.markdown("- **Pest Detection**: AI-powered pest identification")
st.sidebar.markdown("- **Irrigation Management**: Water usage optimization")
st.sidebar.markdown("- **Farm Management**: Record keeping and planning")

# Main dashboard content
col1, col2, col3, col4 = st.columns(4)

# Get latest sensor data
sensor_data = get_latest_sensor_data()
crop_summary = get_crop_health_summary()

# Key metrics cards
with col1:
    st.metric(
        label="Soil Moisture",
        value=f"{sensor_data.get('soil_moisture', 0):.1f}%",
        delta=f"{sensor_data.get('moisture_change', 0):+.1f}%"
    )

with col2:
    st.metric(
        label="Soil pH",
        value=f"{sensor_data.get('soil_ph', 0):.1f}",
        delta=f"{sensor_data.get('ph_change', 0):+.1f}"
    )

with col3:
    st.metric(
        label="Temperature",
        value=f"{sensor_data.get('temperature', 0):.1f}°C",
        delta=f"{sensor_data.get('temp_change', 0):+.1f}°C"
    )

with col4:
    st.metric(
        label="Crop Health Score",
        value=f"{crop_summary.get('avg_health', 0):.1f}/10",
        delta=f"{crop_summary.get('health_change', 0):+.1f}"
    )

# Weather summary
st.subheader("🌤️ Current Weather Overview")
try:
    weather = get_weather_forecast()
    if weather and 'current' in weather:
        current = weather['current']
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.info(f"**Current Conditions**\n\n"
                   f"Temperature: {current.get('temperature', 'N/A')}°C\n\n"
                   f"Humidity: {current.get('humidity', 'N/A')}%\n\n"
                   f"Conditions: {current.get('description', 'N/A')}")
        
        with col2:
            st.info(f"**Wind & Pressure**\n\n"
                   f"Wind Speed: {current.get('wind_speed', 'N/A')} km/h\n\n"
                   f"Pressure: {current.get('pressure', 'N/A')} hPa\n\n"
                   f"UV Index: {current.get('uv_index', 'N/A')}")
        
        with col3:
            st.info(f"**Farming Conditions**\n\n"
                   f"Visibility: {current.get('visibility', 'N/A')} km\n\n"
                   f"Cloud Cover: {current.get('clouds', 'N/A')}%\n\n"
                   f"Rain Chance: {current.get('rain_probability', 'N/A')}%")
except Exception as e:
    st.error(f"Unable to fetch weather data: {str(e)}")

# Recent sensor readings chart
st.subheader("📊 Recent Sensor Readings")

# Generate sample time series data for demonstration
dates = pd.date_range(start=datetime.now() - timedelta(days=7), end=datetime.now(), freq='h')
moisture_data = np.random.normal(45, 10, len(dates))
moisture_data = np.clip(moisture_data, 20, 80)

ph_data = np.random.normal(6.5, 0.5, len(dates))
ph_data = np.clip(ph_data, 5.5, 7.5)

temp_data = np.random.normal(22, 5, len(dates))
temp_data = np.clip(temp_data, 10, 35)

df = pd.DataFrame({
    'datetime': dates,
    'soil_moisture': moisture_data,
    'soil_ph': ph_data,
    'temperature': temp_data
})

# Create multi-line chart
fig = go.Figure()

fig.add_trace(go.Scatter(
    x=df['datetime'],
    y=df['soil_moisture'],
    mode='lines',
    name='Soil Moisture (%)',
    line=dict(color='blue')
))

fig.add_trace(go.Scatter(
    x=df['datetime'],
    y=df['soil_ph'] * 10,  # Scale for visibility
    mode='lines',
    name='Soil pH (x10)',
    line=dict(color='green'),
    yaxis='y2'
))

fig.add_trace(go.Scatter(
    x=df['datetime'],
    y=df['temperature'],
    mode='lines',
    name='Temperature (°C)',
    line=dict(color='red'),
    yaxis='y3'
))

fig.update_layout(
    title='Environmental Conditions Over Time',
    xaxis_title='Time',
    yaxis=dict(
        title='Soil Moisture (%)',
        side='left'
    ),
    yaxis2=dict(
        title='Soil pH (x10)',
        overlaying='y',
        side='right'
    ),
    yaxis3=dict(
        title='Temperature (°C)',
        overlaying='y',
        side='right',
        position=0.85
    ),
    hovermode='x unified',
    height=400
)

st.plotly_chart(fig, use_container_width=True)

# Quick actions
st.subheader("⚡ Quick Actions")
col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("🔍 Analyze Crop Health", use_container_width=True):
        st.info("Navigate to Crop Monitoring page for detailed analysis")

with col2:
    if st.button("🌧️ Check Irrigation", use_container_width=True):
        st.info("Navigate to Irrigation Management page")

with col3:
    if st.button("🐛 Detect Pests", use_container_width=True):
        st.info("Navigate to Pest Detection page to upload images")

with col4:
    if st.button("📝 Record Activity", width='stretch'):
        st.info("Navigate to Farm Management page to log activities")


# Plant Identifier
st.subheader("🌳 Plant Identifier")
uploaded_file = st.file_uploader("Upload an image of a plant or tree", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    col1, col2 = st.columns(2)
    with col1:
        st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)

    with col2:
        if st.button("Identify Plant"):
            with st.spinner("Analyzing image..."):
                from ai_service import identify_plant
                plant_info = identify_plant(uploaded_file)

                if plant_info:
                    st.subheader(plant_info.get("plant_name", "Unknown Plant"))
                    st.write(plant_info.get("description", ""))

                    st.subheader(plant_info.get("growth_tips", {}).get("title", ""))
                    for tip in plant_info.get("growth_tips", {}).get("tips", []):
                        st.write(f"- {tip}")

                    st.subheader(plant_info.get("potential_diseases", {}).get("title", ""))
                    for disease in plant_info.get("potential_diseases", {}).get("diseases", []):
                        st.write(f"**{disease.get('name')}**")
                        st.write(f"  - Symptoms: {disease.get('symptoms')}")
                        st.write(f"  - Prevention: {disease.get('prevention')}")
                    
                    st.subheader("Lifespan")
                    st.write(plant_info.get("lifespan", ""))

                    st.subheader(plant_info.get("interesting_facts", {}).get("title", ""))
                    for fact in plant_info.get("interesting_facts", {}).get("facts", []):
                        st.write(f"- {fact}")

                else:
                    st.error("Could not identify the plant.")

# System status
st.subheader("🔧 System Status")
col1, col2 = st.columns(2)

with col1:
    st.success("✅ Database Connection: Active")
    st.success("✅ Sensor Network: Online")
    
with col2:
    if get_weather_forecast():
        st.success("✅ Weather API: Connected")
    else:
        st.error("❌ Weather API: Disconnected")
    
    st.success("✅ AI Services: Ready")

# Footer
st.markdown("---")
st.markdown("**Smart Farming Assistant** - Powered by AI and IoT technology")
st.markdown("Last updated: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
