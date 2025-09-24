import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
from database import get_sensor_history, get_latest_sensor_data
from ai_service import analyze_crop_health

st.set_page_config(page_title="Crop Monitoring", page_icon="🌱", layout="wide")

st.title("🌱 Crop Monitoring Dashboard")
st.markdown("### Real-time crop health tracking and environmental monitoring")

# Sidebar controls
st.sidebar.header("Monitoring Controls")
time_range = st.sidebar.selectbox(
    "Time Range",
    ["Last 24 Hours", "Last 3 Days", "Last 7 Days", "Last 30 Days"]
)

days_map = {
    "Last 24 Hours": 1,
    "Last 3 Days": 3,
    "Last 7 Days": 7,
    "Last 30 Days": 30
}

selected_days = days_map[time_range]

# Get current sensor data
latest_data = get_latest_sensor_data()

# Current conditions overview
st.subheader("🌡️ Current Environmental Conditions")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    temp = latest_data.get('temperature', 0)
    st.metric("Temperature", f"{temp:.1f}°C", f"{latest_data.get('temp_change', 0):+.1f}°C")

with col2:
    moisture = latest_data.get('soil_moisture', 0)
    st.metric("Soil Moisture", f"{moisture:.1f}%", f"{latest_data.get('moisture_change', 0):+.1f}%")

with col3:
    ph = latest_data.get('soil_ph', 0)
    st.metric("Soil pH", f"{ph:.1f}", f"{latest_data.get('ph_change', 0):+.2f}")

with col4:
    humidity = latest_data.get('humidity', 0)
    st.metric("Humidity", f"{humidity:.1f}%", f"{np.random.uniform(-2, 2):+.1f}%")

with col5:
    nitrogen = latest_data.get('nitrogen', 0)
    st.metric("Nitrogen", f"{nitrogen:.1f} ppm", f"{np.random.uniform(-1, 1):+.1f}")

# AI-powered crop health analysis
st.subheader("🤖 AI Crop Health Analysis")

if st.button("Analyze Current Crop Health", type="primary"):
    with st.spinner("Analyzing crop health..."):
        health_analysis = analyze_crop_health(latest_data)
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            health_score = health_analysis.get('health_score', 5)
            status = health_analysis.get('status', 'Unknown')
            
            # Health score gauge
            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = health_score,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Health Score"},
                delta = {'reference': 8},
                gauge = {
                    'axis': {'range': [None, 10]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 4], 'color': "lightgray"},
                        {'range': [4, 7], 'color': "yellow"},
                        {'range': [7, 10], 'color': "lightgreen"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 9
                    }
                }
            ))
            fig_gauge.update_layout(height=300)
            st.plotly_chart(fig_gauge, use_container_width=True)
            
            st.success(f"**Overall Status: {status}**")
        
        with col2:
            st.write("**Identified Issues:**")
            for issue in health_analysis.get('issues', []):
                st.warning(f"• {issue}")
            
            st.write("**Recommendations:**")
            for rec in health_analysis.get('recommendations', []):
                st.info(f"• {rec}")
            
            st.write("**Optimal Ranges:**")
            optimal = health_analysis.get('optimal_ranges', {})
            for param, range_val in optimal.items():
                st.write(f"• {param.replace('_', ' ').title()}: {range_val}")

# Environmental trends
st.subheader("📈 Environmental Trends")

# Get historical data
temp_data = get_sensor_history('temperature', selected_days)
moisture_data = get_sensor_history('soil_moisture', selected_days)
ph_data = get_sensor_history('soil_ph', selected_days)
humidity_data = get_sensor_history('humidity', selected_days)

if not temp_data.empty:
    # Convert timestamps
    temp_data['timestamp'] = pd.to_datetime(temp_data['timestamp'])
    moisture_data['timestamp'] = pd.to_datetime(moisture_data['timestamp'])
    ph_data['timestamp'] = pd.to_datetime(ph_data['timestamp'])
    humidity_data['timestamp'] = pd.to_datetime(humidity_data['timestamp'])
    
    # Temperature and Humidity chart
    col1, col2 = st.columns(2)
    
    with col1:
        fig_temp = px.line(temp_data, x='timestamp', y='value', 
                          title='Temperature Over Time',
                          labels={'value': 'Temperature (°C)', 'timestamp': 'Time'})
        fig_temp.add_hline(y=25, line_dash="dash", line_color="red", 
                          annotation_text="High Temp Alert")
        fig_temp.add_hline(y=15, line_dash="dash", line_color="blue", 
                          annotation_text="Low Temp Alert")
        st.plotly_chart(fig_temp, use_container_width=True)
    
    with col2:
        fig_humidity = px.line(humidity_data, x='timestamp', y='value',
                              title='Humidity Over Time',
                              labels={'value': 'Humidity (%)', 'timestamp': 'Time'})
        fig_humidity.add_hline(y=80, line_dash="dash", line_color="red",
                              annotation_text="High Humidity")
        fig_humidity.add_hline(y=40, line_dash="dash", line_color="blue",
                              annotation_text="Low Humidity")
        st.plotly_chart(fig_humidity, use_container_width=True)
    
    # Soil conditions
    col1, col2 = st.columns(2)
    
    with col1:
        fig_moisture = px.line(moisture_data, x='timestamp', y='value',
                              title='Soil Moisture Over Time',
                              labels={'value': 'Moisture (%)', 'timestamp': 'Time'})
        fig_moisture.add_hline(y=30, line_dash="dash", line_color="red",
                              annotation_text="Critical Low")
        fig_moisture.add_hline(y=70, line_dash="dash", line_color="orange",
                              annotation_text="High Moisture")
        st.plotly_chart(fig_moisture, use_container_width=True)
    
    with col2:
        fig_ph = px.line(ph_data, x='timestamp', y='value',
                        title='Soil pH Over Time',
                        labels={'value': 'pH Level', 'timestamp': 'Time'})
        fig_ph.add_hline(y=6.0, line_dash="dash", line_color="blue",
                        annotation_text="Optimal Min")
        fig_ph.add_hline(y=7.0, line_dash="dash", line_color="green",
                        annotation_text="Optimal Max")
        st.plotly_chart(fig_ph, use_container_width=True)

# Nutrient levels
st.subheader("🧪 Nutrient Analysis")

nitrogen_data = get_sensor_history('nitrogen', selected_days)
phosphorus_data = get_sensor_history('phosphorus', selected_days)
potassium_data = get_sensor_history('potassium', selected_days)

if not nitrogen_data.empty:
    nitrogen_data['timestamp'] = pd.to_datetime(nitrogen_data['timestamp'])
    phosphorus_data['timestamp'] = pd.to_datetime(phosphorus_data['timestamp'])
    potassium_data['timestamp'] = pd.to_datetime(potassium_data['timestamp'])
    
    # Combine nutrient data
    nutrient_fig = go.Figure()
    
    nutrient_fig.add_trace(go.Scatter(
        x=nitrogen_data['timestamp'],
        y=nitrogen_data['value'],
        mode='lines',
        name='Nitrogen (ppm)',
        line=dict(color='green')
    ))
    
    nutrient_fig.add_trace(go.Scatter(
        x=phosphorus_data['timestamp'],
        y=phosphorus_data['value'],
        mode='lines',
        name='Phosphorus (ppm)',
        line=dict(color='orange')
    ))
    
    nutrient_fig.add_trace(go.Scatter(
        x=potassium_data['timestamp'],
        y=potassium_data['value'],
        mode='lines',
        name='Potassium (ppm)',
        line=dict(color='blue')
    ))
    
    nutrient_fig.update_layout(
        title='Nutrient Levels Over Time',
        xaxis_title='Time',
        yaxis_title='Concentration (ppm)',
        hovermode='x unified'
    )
    
    st.plotly_chart(nutrient_fig, use_container_width=True)

# Current nutrient status
col1, col2, col3 = st.columns(3)

with col1:
    nitrogen_val = latest_data.get('nitrogen', 0)
    if nitrogen_val < 20:
        st.error(f"**Nitrogen: {nitrogen_val:.1f} ppm** - Low")
    elif nitrogen_val > 40:
        st.warning(f"**Nitrogen: {nitrogen_val:.1f} ppm** - High")
    else:
        st.success(f"**Nitrogen: {nitrogen_val:.1f} ppm** - Optimal")

with col2:
    phosphorus_val = latest_data.get('phosphorus', 0)
    if phosphorus_val < 10:
        st.error(f"**Phosphorus: {phosphorus_val:.1f} ppm** - Low")
    elif phosphorus_val > 25:
        st.warning(f"**Phosphorus: {phosphorus_val:.1f} ppm** - High")
    else:
        st.success(f"**Phosphorus: {phosphorus_val:.1f} ppm** - Optimal")

with col3:
    potassium_val = latest_data.get('potassium', 0)
    if potassium_val < 100:
        st.error(f"**Potassium: {potassium_val:.1f} ppm** - Low")
    elif potassium_val > 200:
        st.warning(f"**Potassium: {potassium_val:.1f} ppm** - High")
    else:
        st.success(f"**Potassium: {potassium_val:.1f} ppm** - Optimal")

# Growth tracking
st.subheader("📊 Crop Growth Tracking")

# Mock growth data
growth_dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
growth_data = {
    'Date': growth_dates,
    'Tomatoes': np.cumsum(np.random.uniform(0.8, 1.2, len(growth_dates))),
    'Lettuce': np.cumsum(np.random.uniform(0.6, 1.0, len(growth_dates))),
    'Peppers': np.cumsum(np.random.uniform(0.7, 1.1, len(growth_dates))),
    'Herbs': np.cumsum(np.random.uniform(0.5, 0.9, len(growth_dates)))
}

growth_df = pd.DataFrame(growth_data)

fig_growth = px.line(growth_df, x='Date', y=['Tomatoes', 'Lettuce', 'Peppers', 'Herbs'],
                    title='Crop Growth Progress (Height in cm)',
                    labels={'value': 'Height (cm)', 'variable': 'Crop Type'})

st.plotly_chart(fig_growth, width='stretch')

# Alert system
st.subheader("🚨 Active Alerts")

alerts = []

if moisture < 30:
    alerts.append(("Critical", "Soil moisture critically low", "Immediate irrigation required"))
elif moisture < 40:
    alerts.append(("Warning", "Soil moisture low", "Consider irrigation soon"))

if temp > 30:
    alerts.append(("Warning", "High temperature detected", "Monitor crops for heat stress"))
elif temp < 10:
    alerts.append(("Critical", "Low temperature alert", "Protect crops from cold"))

if ph < 6.0 or ph > 7.5:
    alerts.append(("Warning", "Soil pH outside optimal range", "Consider pH adjustment"))

if nitrogen_val < 15:
    alerts.append(("Info", "Low nitrogen levels", "Consider fertilization"))

if not alerts:
    st.success("✅ No active alerts - All systems normal")
else:
    for level, title, message in alerts:
        if level == "Critical":
            st.error(f"**{title}**: {message}")
        elif level == "Warning":
            st.warning(f"**{title}**: {message}")
        else:
            st.info(f"**{title}**: {message}")

# Export data option
st.subheader("📥 Data Export")
if st.button("Export Current Data"):
    export_data = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'temperature': temp,
        'soil_moisture': moisture,
        'soil_ph': ph,
        'humidity': humidity,
        'nitrogen': nitrogen_val,
        'phosphorus': latest_data.get('phosphorus', 0),
        'potassium': latest_data.get('potassium', 0)
    }
    
    st.download_button(
        label="Download CSV",
        data=pd.DataFrame([export_data]).to_csv(index=False),
        file_name=f"crop_monitoring_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )
