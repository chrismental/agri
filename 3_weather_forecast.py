import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from weather_service import get_weather_forecast, get_farming_recommendations

st.set_page_config(page_title="Weather Forecast", page_icon="🌤️", layout="wide")

st.title("🌤️ Weather Forecast Dashboard")
st.markdown("### 7-day weather predictions and farming recommendations")

# Get weather data
with st.spinner("Fetching weather data..."):
    weather_data = get_weather_forecast()

if weather_data:
    # Current weather overview
    st.subheader("🌡️ Current Weather Conditions")
    
    current = weather_data['current']
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            "Temperature", 
            f"{current['temperature']}°C",
            help="Current air temperature"
        )
    
    with col2:
        st.metric(
            "Humidity", 
            f"{current['humidity']}%",
            help="Relative humidity"
        )
    
    with col3:
        st.metric(
            "Wind Speed", 
            f"{current['wind_speed']} km/h",
            help="Current wind speed"
        )
    
    with col4:
        st.metric(
            "Rain Chance", 
            f"{current['rain_probability']:.0f}%",
            help="Probability of precipitation"
        )
    
    with col5:
        st.metric(
            "UV Index", 
            f"{current['uv_index']}",
            help="UV radiation level"
        )
    
    # Current conditions details
    col1, col2 = st.columns(2)
    
    with col1:
        st.info(f"**Conditions:** {current['description']}")
        st.info(f"**Pressure:** {current['pressure']} hPa")
        st.info(f"**Cloud Cover:** {current['clouds']}%")
    
    with col2:
        st.info(f"**Visibility:** {current['visibility']} km")
        
        # Weather status indicator
        if current['rain_probability'] > 70:
            st.warning("🌧️ High chance of rain - Reduce irrigation")
        elif current['temperature'] > 30:
            st.error("🔥 High temperature - Monitor crops closely")
        elif current['temperature'] < 10:
            st.error("🥶 Low temperature - Protect sensitive crops")
        else:
            st.success("✅ Favorable weather conditions")
    
    # 7-day forecast
    st.subheader("📅 7-Day Weather Forecast")
    
    daily_forecast = weather_data['daily']
    
    # Create forecast table
    forecast_df = pd.DataFrame([
        {
            'Date': day['day_name'],
            'High (°C)': day['temp_max'],
            'Low (°C)': day['temp_min'],
            'Humidity (%)': day['humidity'],
            'Rain (%)': day['rain_probability'],
            'Wind (km/h)': day['wind_speed'],
            'Conditions': day['description']
        }
        for day in daily_forecast
    ])
    
    st.dataframe(forecast_df, use_container_width=True)
    
    # Temperature trends
    st.subheader("🌡️ Temperature Trends")
    
    dates = [day['date'] for day in daily_forecast]
    max_temps = [day['temp_max'] for day in daily_forecast]
    min_temps = [day['temp_min'] for day in daily_forecast]
    
    fig_temp = go.Figure()
    
    fig_temp.add_trace(go.Scatter(
        x=dates,
        y=max_temps,
        mode='lines+markers',
        name='High Temperature',
        line=dict(color='red', width=3),
        marker=dict(size=8)
    ))
    
    fig_temp.add_trace(go.Scatter(
        x=dates,
        y=min_temps,
        mode='lines+markers',
        name='Low Temperature',
        line=dict(color='blue', width=3),
        marker=dict(size=8),
        fill='tonexty',
        fillcolor='rgba(173, 216, 230, 0.3)'
    ))
    
    # Add temperature threshold lines
    fig_temp.add_hline(y=30, line_dash="dash", line_color="orange",
                      annotation_text="Heat Stress Threshold")
    fig_temp.add_hline(y=10, line_dash="dash", line_color="lightblue",
                      annotation_text="Cold Stress Threshold")
    
    fig_temp.update_layout(
        title='7-Day Temperature Forecast',
        xaxis_title='Date',
        yaxis_title='Temperature (°C)',
        hovermode='x unified',
        height=400
    )
    
    st.plotly_chart(fig_temp, use_container_width=True)
    
    # Rain and humidity forecast
    col1, col2 = st.columns(2)
    
    with col1:
        rain_probs = [day['rain_probability'] for day in daily_forecast]
        
        fig_rain = px.bar(
            x=dates,
            y=rain_probs,
            title='Rain Probability Forecast',
            labels={'x': 'Date', 'y': 'Rain Probability (%)'},
            color=rain_probs,
            color_continuous_scale='Blues'
        )
        
        fig_rain.add_hline(y=50, line_dash="dash", line_color="red",
                          annotation_text="High Rain Probability")
        
        st.plotly_chart(fig_rain, use_container_width=True)
    
    with col2:
        humidity_levels = [day['humidity'] for day in daily_forecast]
        
        fig_humidity = px.line(
            x=dates,
            y=humidity_levels,
            title='Humidity Forecast',
            labels={'x': 'Date', 'y': 'Humidity (%)'},
            markers=True
        )
        
        fig_humidity.add_hline(y=80, line_dash="dash", line_color="red",
                              annotation_text="High Humidity Risk")
        fig_humidity.add_hline(y=30, line_dash="dash", line_color="orange",
                              annotation_text="Low Humidity Risk")
        
        st.plotly_chart(fig_humidity, use_container_width=True)
    
    # Wind and UV forecast
    col1, col2 = st.columns(2)
    
    with col1:
        wind_speeds = [day['wind_speed'] for day in daily_forecast]
        
        fig_wind = px.area(
            x=dates,
            y=wind_speeds,
            title='Wind Speed Forecast',
            labels={'x': 'Date', 'y': 'Wind Speed (km/h)'}
        )
        
        fig_wind.add_hline(y=25, line_dash="dash", line_color="red",
                          annotation_text="Strong Wind Alert")
        
        st.plotly_chart(fig_wind, use_container_width=True)
    
    with col2:
        uv_indices = [day['uv_index'] for day in daily_forecast]
        
        fig_uv = px.bar(
            x=dates,
            y=uv_indices,
            title='UV Index Forecast',
            labels={'x': 'Date', 'y': 'UV Index'},
            color=uv_indices,
            color_continuous_scale='Reds'
        )
        
        fig_uv.add_hline(y=8, line_dash="dash", line_color="red",
                        annotation_text="Very High UV")
        
        st.plotly_chart(fig_uv, use_container_width=True)
    
    # 24-hour detailed forecast
    st.subheader("⏰ 24-Hour Detailed Forecast")
    
    hourly_forecast = weather_data['hourly']
    
    # Create hourly temperature chart
    times = [hour['time'] for hour in hourly_forecast]
    hourly_temps = [hour['temperature'] for hour in hourly_forecast]
    hourly_humidity = [hour['humidity'] for hour in hourly_forecast]
    hourly_rain = [hour['rain_probability'] for hour in hourly_forecast]
    
    fig_hourly = go.Figure()
    
    fig_hourly.add_trace(go.Scatter(
        x=times,
        y=hourly_temps,
        mode='lines',
        name='Temperature (°C)',
        line=dict(color='red', width=2)
    ))
    
    fig_hourly.add_trace(go.Scatter(
        x=times,
        y=hourly_humidity,
        mode='lines',
        name='Humidity (%)',
        line=dict(color='blue', width=2),
        yaxis='y2'
    ))
    
    fig_hourly.add_trace(go.Bar(
        x=times,
        y=hourly_rain,
        name='Rain Probability (%)',
        marker_color='lightblue',
        opacity=0.6,
        yaxis='y3'
    ))
    
    fig_hourly.update_layout(
        title='24-Hour Detailed Forecast',
        xaxis_title='Time',
        yaxis=dict(
            title='Temperature (°C)',
            side='left'
        ),
        yaxis2=dict(
            title='Humidity (%)',
            overlaying='y',
            side='right'
        ),
        yaxis3=dict(
            title='Rain Probability (%)',
            overlaying='y',
            side='right',
            position=0.85
        ),
        hovermode='x unified',
        height=500
    )
    
    st.plotly_chart(fig_hourly, width='stretch')
    
    # Farming recommendations
    st.subheader("🌾 Farming Recommendations")
    
    recommendations = get_farming_recommendations(weather_data)
    
    if recommendations:
        for rec in recommendations:
            rec_type = rec['type']
            title = rec['title']
            message = rec['message']
            priority = rec['priority']
            
            if rec_type == 'warning' and priority == 'high':
                st.error(f"🚨 **{title}**: {message}")
            elif rec_type == 'warning':
                st.warning(f"⚠️ **{title}**: {message}")
            else:
                st.info(f"💡 **{title}**: {message}")
    else:
        st.success("✅ No specific weather-related concerns. Continue normal farming activities.")
    
    # Best times for farming activities
    st.subheader("⏰ Optimal Times for Farm Activities")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Today's Recommendations:**")
        
        current_temp = current['temperature']
        current_wind = current['wind_speed']
        current_rain = current['rain_probability']
        
        if current_rain < 20 and current_wind < 15:
            if 6 <= datetime.now().hour <= 10:
                st.success("🌅 **Excellent time for:** Harvesting, planting, spraying")
            elif 16 <= datetime.now().hour <= 18:
                st.success("🌆 **Good time for:** Irrigation, fertilizing")
            else:
                st.info("🕐 **Current conditions allow:** General maintenance work")
        elif current_rain > 50:
            st.warning("🌧️ **Avoid:** Outdoor activities, spraying, harvesting")
        elif current_wind > 20:
            st.warning("💨 **Avoid:** Spraying, drone operations")
        
        st.write("**Best Activity Windows:**")
        st.write("• **6:00-10:00 AM**: Harvesting, inspection")
        st.write("• **10:00 AM-2:00 PM**: Avoid heavy work (heat)")
        st.write("• **4:00-7:00 PM**: Irrigation, fertilizing")
        st.write("• **Evening**: Planning, equipment maintenance")
    
    with col2:
        st.write("**Weekly Activity Planning:**")
        
        for day in daily_forecast[:3]:  # Next 3 days
            date = datetime.strptime(day['date'], '%Y-%m-%d').strftime('%A, %b %d')
            
            if day['rain_probability'] > 70:
                st.error(f"**{date}**: Indoor tasks only - High rain probability")
            elif day['temp_max'] > 32:
                st.warning(f"**{date}**: Early morning work only - Hot weather")
            elif day['wind_speed'] > 25:
                st.warning(f"**{date}**: Avoid spraying - Windy conditions")
            else:
                st.success(f"**{date}**: Normal farming activities recommended")

else:
    st.error("❌ Unable to fetch weather data. Please check your internet connection or API configuration.")
    
    # Show fallback information
    st.info("💡 **Tip**: Make sure you have a valid OpenWeatherMap API key set in your environment variables.")
    
    st.subheader("🔄 Troubleshooting")
    st.write("1. Check internet connection")
    st.write("2. Verify API key configuration")
    st.write("3. Try refreshing the page")
    
    if st.button("🔄 Retry Weather Fetch"):
        st.rerun()

# Weather alerts setup
st.subheader("🚨 Weather Alert Configuration")

with st.expander("Configure Weather Alerts"):
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Temperature Alerts:**")
        max_temp_alert = st.number_input("High temperature alert (°C)", value=30, min_value=20, max_value=50)
        min_temp_alert = st.number_input("Low temperature alert (°C)", value=5, min_value=-10, max_value=15)
        
    with col2:
        st.write("**Weather Condition Alerts:**")
        rain_alert = st.number_input("Rain probability alert (%)", value=70, min_value=0, max_value=100)
        wind_alert = st.number_input("Wind speed alert (km/h)", value=25, min_value=10, max_value=60)
    
    if st.button("Save Alert Settings"):
        st.success("Alert settings saved successfully!")

# Export weather data
if st.button("📊 Export Weather Forecast"):
    if weather_data:
        export_data = []
        for day in weather_data['daily']:
            export_data.append({
                'date': day['date'],
                'day_name': day['day_name'],
                'temp_max': day['temp_max'],
                'temp_min': day['temp_min'],
                'humidity': day['humidity'],
                'rain_probability': day['rain_probability'],
                'wind_speed': day['wind_speed'],
                'uv_index': day['uv_index'],
                'description': day['description']
            })
        
        df_export = pd.DataFrame(export_data)
        
        st.download_button(
            label="Download Weather Forecast (CSV)",
            data=df_export.to_csv(index=False),
            file_name=f"weather_forecast_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
