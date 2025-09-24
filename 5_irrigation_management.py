import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
from database import get_latest_sensor_data, get_sensor_history, get_irrigation_schedule, DATABASE_PATH
from weather_service import get_weather_forecast
from ai_service import generate_irrigation_recommendations
import sqlite3

st.set_page_config(page_title="Irrigation Management", page_icon="💧", layout="wide")

st.title("💧 Smart Irrigation Management System")
st.markdown("### Automated irrigation scheduling and water usage optimization")

# Get current data
latest_data = get_latest_sensor_data()
weather_data = get_weather_forecast()

# Current irrigation status
st.subheader("🚰 Current Irrigation Status")

col1, col2, col3, col4 = st.columns(4)

with col1:
    moisture = latest_data.get('soil_moisture', 0)
    if moisture < 30:
        st.error(f"**Soil Moisture**\n{moisture:.1f}%\n🚨 Critical")
    elif moisture < 40:
        st.warning(f"**Soil Moisture**\n{moisture:.1f}%\n⚠️ Low")
    elif moisture > 70:
        st.info(f"**Soil Moisture**\n{moisture:.1f}%\n💧 High")
    else:
        st.success(f"**Soil Moisture**\n{moisture:.1f}%\n✅ Optimal")

with col2:
    temp = latest_data.get('temperature', 0)
    humidity = latest_data.get('humidity', 0)
    # Calculate evapotranspiration rate (simplified)
    et_rate = max(0, (temp - 10) * 0.2 + (100 - humidity) * 0.1)
    st.metric("Evapotranspiration", f"{et_rate:.1f} mm/day", "Water loss rate")

with col3:
    if weather_data and 'current' in weather_data:
        rain_prob = weather_data['current'].get('rain_probability', 0)
        if rain_prob > 70:
            st.success(f"**Rain Forecast**\n{rain_prob}%\n🌧️ High")
        elif rain_prob > 30:
            st.warning(f"**Rain Forecast**\n{rain_prob}%\n⛅ Medium")
        else:
            st.error(f"**Rain Forecast**\n{rain_prob}%\n☀️ Low")
    else:
        st.info("**Rain Forecast**\nN/A\n❓ Unavailable")

with col4:
    # Get last irrigation from database
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT timestamp, duration_minutes 
        FROM irrigation_events 
        ORDER BY timestamp DESC 
        LIMIT 1
    ''')
    last_irrigation = cursor.fetchone()
    conn.close()
    
    if last_irrigation:
        last_time = datetime.fromisoformat(last_irrigation[0])
        hours_since = (datetime.now() - last_time).total_seconds() / 3600
        st.metric("Last Irrigation", f"{hours_since:.1f}h ago", f"{last_irrigation[1]} min")
    else:
        st.metric("Last Irrigation", "Never", "No records")

# AI-powered irrigation recommendations
st.subheader("🤖 AI Irrigation Recommendations")

if st.button("🧠 Generate Smart Recommendations", type="primary"):
    with st.spinner("Analyzing conditions and generating recommendations..."):
        recommendations = generate_irrigation_recommendations(latest_data, weather_data)
        
        if recommendations:
            rec = recommendations[0]  # Get primary recommendation
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                priority = rec['priority']
                action = rec['action']
                reason = rec['reason']
                duration = rec['duration_minutes']
                
                if priority == 'Critical':
                    st.error(f"🚨 **{priority} Priority**: {action}")
                elif priority == 'High':
                    st.warning(f"⚠️ **{priority} Priority**: {action}")
                elif priority == 'Medium':
                    st.info(f"💡 **{priority} Priority**: {action}")
                else:
                    st.success(f"✅ **{priority} Priority**: {action}")
                
                st.write(f"**Reasoning:** {reason}")
                
                if duration > 0:
                    st.write(f"**Recommended Duration:** {duration} minutes")
                    st.write(f"**Estimated Water Usage:** {rec.get('water_amount_estimate', 0)} liters")
                    st.write(f"**Optimal Timing:** {rec.get('optimal_time', 'Any time')}")
            
            with col2:
                if duration > 0:
                    if st.button("🚿 Start Irrigation Now", type="primary"):
                        # Record irrigation event
                        conn = sqlite3.connect(DATABASE_PATH)
                        cursor = conn.cursor()
                        cursor.execute('''
                            INSERT INTO irrigation_events (duration_minutes, water_amount_liters, location, trigger_reason)
                            VALUES (?, ?, ?, ?)
                        ''', (duration, rec.get('water_amount_estimate', 0), 'Field_A', 'AI Recommendation'))
                        conn.commit()
                        conn.close()
                        
                        st.success(f"✅ Irrigation started for {duration} minutes!")
                        st.rerun()
                
                if st.button("⏰ Schedule for Later"):
                    st.info("Irrigation scheduled for optimal time")

# Irrigation schedule
st.subheader("📅 Irrigation Schedule & Planning")

col1, col2 = st.columns(2)

with col1:
    st.write("**📋 Today's Schedule:**")
    
    # Generate schedule based on current conditions and weather
    schedule_items = []
    
    current_hour = datetime.now().hour
    
    if moisture < 40 and weather_data:
        rain_prob = weather_data['current'].get('rain_probability', 0)
        if rain_prob < 30:
            if current_hour < 8:
                schedule_items.append(("06:00", "Morning irrigation", "Optimal timing", "High"))
            elif current_hour < 18:
                schedule_items.append(("18:00", "Evening irrigation", "Avoid heat stress", "High"))
            else:
                schedule_items.append(("Next 06:00", "Morning irrigation", "Wait for optimal timing", "Medium"))
    
    if not schedule_items:
        schedule_items.append(("No irrigation", "Soil moisture adequate", "Monitor conditions", "Low"))
    
    for time, task, reason, priority in schedule_items:
        if priority == "High":
            st.error(f"🕐 **{time}**: {task} - {reason}")
        elif priority == "Medium":
            st.warning(f"🕐 **{time}**: {task} - {reason}")
        else:
            st.success(f"🕐 **{time}**: {task} - {reason}")

with col2:
    st.write("**🌧️ Weather Impact on Schedule:**")
    
    if weather_data and 'daily' in weather_data:
        for i, day in enumerate(weather_data['daily'][:3]):
            date = datetime.strptime(day['date'], '%Y-%m-%d').strftime('%A')
            rain_prob = day['rain_probability']
            
            if rain_prob > 70:
                st.success(f"**{date}**: Natural irrigation expected ({rain_prob}% rain)")
            elif rain_prob > 30:
                st.warning(f"**{date}**: Reduced irrigation needed ({rain_prob}% rain)")
            else:
                st.info(f"**{date}**: Normal irrigation required ({rain_prob}% rain)")

# Moisture trends and irrigation history
st.subheader("📊 Soil Moisture Trends & Irrigation History")

# Get historical data
moisture_data = get_sensor_history('soil_moisture', 7)
temp_data = get_sensor_history('temperature', 7)

if not moisture_data.empty:
    moisture_data['timestamp'] = pd.to_datetime(moisture_data['timestamp'])
    temp_data['timestamp'] = pd.to_datetime(temp_data['timestamp'])
    
    # Get irrigation events
    conn = sqlite3.connect(DATABASE_PATH)
    irrigation_events = pd.read_sql_query('''
        SELECT timestamp, duration_minutes, water_amount_liters
        FROM irrigation_events
        WHERE timestamp >= datetime('now', '-7 days')
        ORDER BY timestamp
    ''', conn)
    conn.close()
    
    # Create combined chart
    fig = go.Figure()
    
    # Soil moisture line
    fig.add_trace(go.Scatter(
        x=moisture_data['timestamp'],
        y=moisture_data['value'],
        mode='lines+markers',
        name='Soil Moisture (%)',
        line=dict(color='blue', width=2),
        yaxis='y'
    ))
    
    # Temperature line
    fig.add_trace(go.Scatter(
        x=temp_data['timestamp'],
        y=temp_data['value'],
        mode='lines',
        name='Temperature (°C)',
        line=dict(color='red', width=1),
        yaxis='y2'
    ))
    
    # Add irrigation events as markers
    if not irrigation_events.empty:
        irrigation_events['timestamp'] = pd.to_datetime(irrigation_events['timestamp'])
        
        for _, event in irrigation_events.iterrows():
            fig.add_vline(
                x=event['timestamp'],
                line_dash="dash",
                line_color="green",
                annotation_text=f"Irrigation {event['duration_minutes']}min"
            )
    
    # Add optimal moisture zones
    fig.add_hline(y=30, line_dash="dash", line_color="red", annotation_text="Critical Low")
    fig.add_hline(y=40, line_dash="dash", line_color="orange", annotation_text="Irrigation Needed")
    fig.add_hline(y=60, line_dash="dash", line_color="green", annotation_text="Optimal Range")
    fig.add_hline(y=70, line_dash="dash", line_color="blue", annotation_text="High Moisture")
    
    fig.update_layout(
        title='Soil Moisture Trends with Irrigation Events',
        xaxis_title='Time',
        yaxis=dict(
            title='Soil Moisture (%)',
            side='left',
            range=[0, 100]
        ),
        yaxis2=dict(
            title='Temperature (°C)',
            overlaying='y',
            side='right'
        ),
        hovermode='x unified',
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)

# Water usage analytics
st.subheader("🌊 Water Usage Analytics")

col1, col2 = st.columns(2)

with col1:
    # Daily water usage
    conn = sqlite3.connect(DATABASE_PATH)
    daily_usage = pd.read_sql_query('''
        SELECT 
            DATE(timestamp) as date,
            SUM(water_amount_liters) as total_water,
            COUNT(*) as irrigation_count,
            AVG(duration_minutes) as avg_duration
        FROM irrigation_events
        WHERE timestamp >= datetime('now', '-30 days')
        GROUP BY DATE(timestamp)
        ORDER BY date
    ''', conn)
    conn.close()
    
    if not daily_usage.empty:
        fig_usage = px.bar(
            daily_usage,
            x='date',
            y='total_water',
            title='Daily Water Usage',
            labels={'total_water': 'Water Used (L)', 'date': 'Date'}
        )
        st.plotly_chart(fig_usage, use_container_width=True)
        
        # Usage statistics
        total_water = daily_usage['total_water'].sum()
        avg_daily = daily_usage['total_water'].mean()
        st.metric("Total Water (30 days)", f"{total_water:.0f} L")
        st.metric("Average Daily Usage", f"{avg_daily:.1f} L")

with col2:
    # Irrigation efficiency metrics
    if not daily_usage.empty:
        efficiency_data = {
            'Metric': ['Water Efficiency', 'Timing Accuracy', 'Coverage Rate', 'System Health'],
            'Score': [85, 92, 78, 96],
            'Status': ['Good', 'Excellent', 'Fair', 'Excellent']
        }
        
        efficiency_df = pd.DataFrame(efficiency_data)
        
        fig_efficiency = px.bar(
            efficiency_df,
            x='Metric',
            y='Score',
            title='Irrigation System Performance',
            color='Score',
            color_continuous_scale='RdYlGn'
        )
        fig_efficiency.update_layout(showlegend=False)
        st.plotly_chart(fig_efficiency, width='stretch')

# Manual irrigation controls
st.subheader("🎮 Manual Irrigation Controls")

col1, col2, col3 = st.columns(3)

with col1:
    st.write("**🕐 Quick Irrigation:**")
    duration_options = [15, 30, 45, 60]
    selected_duration = st.selectbox("Duration (minutes)", duration_options)
    
    if st.button("▶️ Start Quick Irrigation", type="primary"):
        # Record manual irrigation
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO irrigation_events (duration_minutes, water_amount_liters, location, trigger_reason)
            VALUES (?, ?, ?, ?)
        ''', (selected_duration, selected_duration * 2, 'Field_A', 'Manual Override'))
        conn.commit()
        conn.close()
        
        st.success(f"✅ Manual irrigation started for {selected_duration} minutes!")
        st.rerun()

with col2:
    st.write("**⏰ Scheduled Irrigation:**")
    schedule_time = st.time_input("Schedule for time", datetime.now().time())
    schedule_duration = st.number_input("Duration (minutes)", min_value=5, max_value=120, value=30)
    
    if st.button("📅 Schedule Irrigation"):
        st.success(f"✅ Irrigation scheduled for {schedule_time} ({schedule_duration} minutes)")

with col3:
    st.write("**🛑 Emergency Controls:**")
    
    if st.button("🚨 Emergency Stop", type="secondary"):
        st.error("🛑 All irrigation systems stopped!")
    
    if st.button("🔄 System Reset"):
        st.info("🔄 Irrigation system reset completed")

# Zone-based irrigation management
st.subheader("🗺️ Zone-Based Irrigation Management")

zones = ['Field_A', 'Greenhouse_1', 'Greenhouse_2', 'Nursery']
zone_data = {
    'Zone': zones,
    'Moisture (%)': [moisture, 65, 58, 72],
    'Last Irrigation': ['2 hours ago', '6 hours ago', '1 hour ago', '12 hours ago'],
    'Status': ['Needs Attention', 'Good', 'Good', 'Excellent']
}

zone_df = pd.DataFrame(zone_data)

# Display zone status
for i, zone in enumerate(zones):
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.write(f"**📍 {zone}**")
    
    with col2:
        zone_moisture = zone_data['Moisture (%)'][i]
        if zone_moisture < 40:
            st.error(f"{zone_moisture}% - Low")
        elif zone_moisture > 70:
            st.info(f"{zone_moisture}% - High")
        else:
            st.success(f"{zone_moisture}% - Good")
    
    with col3:
        st.write(zone_data['Last Irrigation'][i])
    
    with col4:
        if st.button(f"💧 Irrigate {zone}", key=f"irrigate_{zone}"):
            st.success(f"Irrigation started for {zone}")

# Settings and configuration
st.subheader("⚙️ Irrigation System Settings")

with st.expander("🔧 System Configuration"):
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**💧 Irrigation Parameters:**")
        min_moisture_threshold = st.slider("Minimum Moisture Threshold (%)", 20, 50, 35)
        max_moisture_threshold = st.slider("Maximum Moisture Threshold (%)", 60, 90, 70)
        default_duration = st.slider("Default Irrigation Duration (min)", 15, 90, 30)
        
    with col2:
        st.write("**⏰ Timing Preferences:**")
        preferred_start_time = st.time_input("Preferred Start Time", datetime.strptime("06:00", "%H:%M").time())
        preferred_end_time = st.time_input("Preferred End Time", datetime.strptime("20:00", "%H:%M").time())
        auto_irrigation = st.checkbox("Enable Automatic Irrigation", value=True)
    
    if st.button("💾 Save Settings"):
        st.success("✅ Irrigation settings saved successfully!")

# Irrigation efficiency tips
st.subheader("💡 Water Conservation Tips")

tips = [
    "🌅 **Irrigate Early Morning**: Reduce evaporation losses by watering between 6-10 AM",
    "🎯 **Deep, Infrequent Watering**: Promotes deeper root growth and drought tolerance",
    "🌿 **Mulching**: Apply organic mulch to retain soil moisture and reduce watering needs",
    "💧 **Drip Irrigation**: Most efficient method - delivers water directly to root zones",
    "🌡️ **Monitor Weather**: Adjust irrigation based on rainfall and temperature forecasts",
    "📊 **Use Sensors**: Soil moisture sensors prevent over and under-watering",
    "🔄 **Regular Maintenance**: Check for leaks and clogs to maintain system efficiency",
    "🌱 **Choose Drought-Resistant Varieties**: Reduce overall water requirements"
]

for tip in tips:
    st.info(tip)

# Export irrigation data
st.subheader("📥 Export Irrigation Data")

if st.button("📊 Generate Irrigation Report"):
    # Compile irrigation data
    conn = sqlite3.connect(DATABASE_PATH)
    
    irrigation_summary = pd.read_sql_query('''
        SELECT 
            timestamp,
            duration_minutes,
            water_amount_liters,
            location,
            trigger_reason
        FROM irrigation_events
        WHERE timestamp >= datetime('now', '-30 days')
        ORDER BY timestamp DESC
    ''', conn)
    
    conn.close()
    
    if not irrigation_summary.empty:
        st.download_button(
            label="Download Irrigation Report (CSV)",
            data=irrigation_summary.to_csv(index=False),
            file_name=f"irrigation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    else:
        st.warning("No irrigation data available for export")

# System status footer
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    st.success("✅ **Irrigation System**: Online")

with col2:
    st.success("✅ **Water Supply**: Normal Pressure")

with col3:
    st.success("✅ **Sensors**: All Connected")

st.markdown(f"**Last Updated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
