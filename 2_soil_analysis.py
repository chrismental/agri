import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
from database import get_sensor_history, get_latest_sensor_data, insert_sensor_reading

st.set_page_config(page_title="Soil Analysis", page_icon="🌍", layout="wide")

st.title("🌍 Soil Analysis Dashboard")
st.markdown("### Comprehensive soil condition monitoring and recommendations")

# Get latest soil data
latest_data = get_latest_sensor_data()

# Soil health overview
st.subheader("🔍 Current Soil Conditions")

col1, col2, col3, col4 = st.columns(4)

with col1:
    moisture = latest_data.get('soil_moisture', 0)
    if moisture < 30:
        st.error(f"**Soil Moisture**\n{moisture:.1f}%\nCritically Low")
    elif moisture < 40:
        st.warning(f"**Soil Moisture**\n{moisture:.1f}%\nBelow Optimal")
    elif moisture > 70:
        st.warning(f"**Soil Moisture**\n{moisture:.1f}%\nToo High")
    else:
        st.success(f"**Soil Moisture**\n{moisture:.1f}%\nOptimal")

with col2:
    ph = latest_data.get('soil_ph', 0)
    if ph < 6.0:
        st.error(f"**Soil pH**\n{ph:.1f}\nToo Acidic")
    elif ph > 7.5:
        st.error(f"**Soil pH**\n{ph:.1f}\nToo Alkaline")
    elif 6.0 <= ph <= 7.0:
        st.success(f"**Soil pH**\n{ph:.1f}\nOptimal")
    else:
        st.warning(f"**Soil pH**\n{ph:.1f}\nAcceptable")

with col3:
    nitrogen = latest_data.get('nitrogen', 0)
    if nitrogen < 15:
        st.error(f"**Nitrogen**\n{nitrogen:.1f} ppm\nLow")
    elif nitrogen > 40:
        st.warning(f"**Nitrogen**\n{nitrogen:.1f} ppm\nHigh")
    else:
        st.success(f"**Nitrogen**\n{nitrogen:.1f} ppm\nGood")

with col4:
    temp = latest_data.get('temperature', 0)
    if temp < 15:
        st.warning(f"**Soil Temp**\n{temp:.1f}°C\nCool")
    elif temp > 25:
        st.warning(f"**Soil Temp**\n{temp:.1f}°C\nWarm")
    else:
        st.success(f"**Soil Temp**\n{temp:.1f}°C\nOptimal")

# Detailed nutrient analysis
st.subheader("🧪 Nutrient Analysis")

col1, col2 = st.columns(2)

with col1:
    # NPK levels
    nitrogen_val = latest_data.get('nitrogen', 0)
    phosphorus_val = latest_data.get('phosphorus', 0)
    potassium_val = latest_data.get('potassium', 0)
    
    fig_npk = go.Figure()
    
    nutrients = ['Nitrogen', 'Phosphorus', 'Potassium']
    values = [nitrogen_val, phosphorus_val, potassium_val]
    optimal_min = [20, 10, 100]
    optimal_max = [35, 20, 180]
    
    colors = []
    for i, val in enumerate(values):
        if val < optimal_min[i]:
            colors.append('red')
        elif val > optimal_max[i]:
            colors.append('orange')
        else:
            colors.append('green')
    
    fig_npk.add_trace(go.Bar(
        x=nutrients,
        y=values,
        marker_color=colors,
        text=[f'{v:.1f}' for v in values],
        textposition='auto'
    ))
    
    # Add optimal ranges as lines
    for i, nutrient in enumerate(nutrients):
        fig_npk.add_hline(y=optimal_min[i], line_dash="dash", line_color="blue",
                         annotation_text=f"Min {nutrient}")
        fig_npk.add_hline(y=optimal_max[i], line_dash="dash", line_color="green",
                         annotation_text=f"Max {nutrient}")
    
    fig_npk.update_layout(
        title='NPK Nutrient Levels',
        yaxis_title='Concentration (ppm)',
        showlegend=False
    )
    
    st.plotly_chart(fig_npk, use_container_width=True)

with col2:
    # Nutrient status summary
    st.write("**Nutrient Status Summary:**")
    
    nutrients_info = [
        ("Nitrogen", nitrogen_val, 20, 35, "Promotes leaf growth and chlorophyll production"),
        ("Phosphorus", phosphorus_val, 10, 20, "Essential for root development and flowering"),
        ("Potassium", potassium_val, 100, 180, "Improves disease resistance and water regulation")
    ]
    
    for name, value, min_val, max_val, description in nutrients_info:
        if value < min_val:
            status = "🔴 Low"
            recommendation = f"Apply {name.lower()} fertilizer"
        elif value > max_val:
            status = "🟡 High"
            recommendation = "Reduce fertilization, monitor runoff"
        else:
            status = "🟢 Optimal"
            recommendation = "Maintain current levels"
        
        st.write(f"**{name}**: {value:.1f} ppm - {status}")
        st.write(f"*{description}*")
        st.write(f"Recommendation: {recommendation}")
        st.write("---")

# Soil moisture trends
st.subheader("💧 Soil Moisture Analysis")

time_range = st.selectbox("Select Time Range", ["Last 24 Hours", "Last 3 Days", "Last 7 Days"])
days_map = {"Last 24 Hours": 1, "Last 3 Days": 3, "Last 7 Days": 7}
selected_days = days_map[time_range]

moisture_data = get_sensor_history('soil_moisture', selected_days)

if not moisture_data.empty:
    moisture_data['timestamp'] = pd.to_datetime(moisture_data['timestamp'])
    
    fig_moisture = px.line(moisture_data, x='timestamp', y='value',
                          title='Soil Moisture Trends',
                          labels={'value': 'Moisture (%)', 'timestamp': 'Time'})
    
    # Add irrigation recommendations zones
    fig_moisture.add_hline(y=30, line_dash="dash", line_color="red",
                          annotation_text="Critical - Immediate Irrigation")
    fig_moisture.add_hline(y=40, line_dash="dash", line_color="orange",
                          annotation_text="Low - Schedule Irrigation")
    fig_moisture.add_hline(y=60, line_dash="dash", line_color="green",
                          annotation_text="Optimal Range")
    fig_moisture.add_hline(y=70, line_dash="dash", line_color="blue",
                          annotation_text="High - Check Drainage")
    
    fig_moisture.update_layout(
        yaxis=dict(range=[0, 100]),
        hovermode='x unified'
    )
    
    st.plotly_chart(fig_moisture, use_container_width=True)

# pH analysis
st.subheader("⚗️ Soil pH Analysis")

col1, col2 = st.columns(2)

with col1:
    ph_data = get_sensor_history('soil_ph', selected_days)
    
    if not ph_data.empty:
        ph_data['timestamp'] = pd.to_datetime(ph_data['timestamp'])
        
        fig_ph = px.line(ph_data, x='timestamp', y='value',
                        title='Soil pH Trends',
                        labels={'value': 'pH Level', 'timestamp': 'Time'})
        
        # Add optimal pH ranges
        fig_ph.add_hrect(y0=6.0, y1=7.0, fillcolor="green", opacity=0.2,
                        annotation_text="Optimal Range")
        fig_ph.add_hline(y=5.5, line_dash="dash", line_color="red",
                        annotation_text="Too Acidic")
        fig_ph.add_hline(y=7.5, line_dash="dash", line_color="red",
                        annotation_text="Too Alkaline")
        
        fig_ph.update_layout(yaxis=dict(range=[5.0, 8.5]))
        st.plotly_chart(fig_ph, use_container_width=True)

with col2:
    st.write("**pH Management Guide:**")
    
    current_ph = latest_data.get('soil_ph', 6.5)
    
    if current_ph < 6.0:
        st.error("**Soil is too acidic**")
        st.write("**Recommendations:**")
        st.write("• Add agricultural lime")
        st.write("• Use wood ash (small amounts)")
        st.write("• Apply crushed eggshells")
        st.write("• Consider dolomite lime for Mg deficiency")
    elif current_ph > 7.5:
        st.error("**Soil is too alkaline**")
        st.write("**Recommendations:**")
        st.write("• Add sulfur or sulfate fertilizers")
        st.write("• Use acidic organic matter")
        st.write("• Apply iron sulfate")
        st.write("• Add pine needles or peat moss")
    else:
        st.success("**pH levels are acceptable**")
        st.write("**Maintenance:**")
        st.write("• Continue regular monitoring")
        st.write("• Use balanced fertilizers")
        st.write("• Add organic compost")
        st.write("• Test pH monthly")
    
    st.info(f"**Current pH: {current_ph:.1f}**")

# Soil composition analysis
st.subheader("🌱 Soil Composition & Health Score")

col1, col2 = st.columns(2)

with col1:
    # Calculate soil health score
    scores = {
        'moisture': min(100, max(0, 100 - abs(moisture - 50) * 2)),
        'ph': min(100, max(0, 100 - abs(ph - 6.5) * 20)),
        'nitrogen': min(100, max(0, (nitrogen_val / 35) * 100)),
        'phosphorus': min(100, max(0, (phosphorus_val / 20) * 100)),
        'potassium': min(100, max(0, (potassium_val / 180) * 100))
    }
    
    overall_score = sum(scores.values()) / len(scores)
    
    # Radar chart for soil health
    categories = list(scores.keys())
    values = list(scores.values())
    
    fig_radar = go.Figure()
    
    fig_radar.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name='Current Levels'
    ))
    
    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )),
        showlegend=True,
        title="Soil Health Score Breakdown"
    )
    
    st.plotly_chart(fig_radar, use_container_width=True)

with col2:
    # Overall health score gauge
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = overall_score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Overall Soil Health"},
        delta = {'reference': 80},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 75], 'color': "yellow"},
                {'range': [75, 100], 'color': "lightgreen"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    fig_gauge.update_layout(height=300)
    st.plotly_chart(fig_gauge, width='stretch')
    
    if overall_score >= 80:
        st.success(f"**Excellent Soil Health ({overall_score:.1f}/100)**")
    elif overall_score >= 60:
        st.warning(f"**Good Soil Health ({overall_score:.1f}/100)**")
    else:
        st.error(f"**Poor Soil Health ({overall_score:.1f}/100)**")

# Recommendations based on analysis
st.subheader("💡 Personalized Recommendations")

recommendations = []

if moisture < 30:
    recommendations.append(("🚨 Critical", "Immediate irrigation required", "Soil moisture is critically low"))
elif moisture < 40:
    recommendations.append(("⚠️ High Priority", "Schedule irrigation within 4 hours", "Soil moisture below optimal"))

if ph < 6.0:
    recommendations.append(("⚠️ High Priority", "Apply lime to raise pH", f"Current pH ({ph:.1f}) is too acidic"))
elif ph > 7.5:
    recommendations.append(("⚠️ High Priority", "Apply sulfur to lower pH", f"Current pH ({ph:.1f}) is too alkaline"))

if nitrogen_val < 15:
    recommendations.append(("📈 Medium Priority", "Apply nitrogen fertilizer", "Nitrogen levels are below optimal"))

if phosphorus_val < 10:
    recommendations.append(("📈 Medium Priority", "Add phosphorus supplement", "Phosphorus levels need improvement"))

if potassium_val < 100:
    recommendations.append(("📈 Medium Priority", "Apply potassium fertilizer", "Potassium levels are insufficient"))

if not recommendations:
    st.success("✅ **No immediate actions required** - Soil conditions are within acceptable ranges")
    st.info("Continue regular monitoring and maintain current care practices")
else:
    for priority, action, reason in recommendations:
        if "Critical" in priority:
            st.error(f"{priority}: **{action}** - {reason}")
        elif "High Priority" in priority:
            st.warning(f"{priority}: **{action}** - {reason}")
        else:
            st.info(f"{priority}: **{action}** - {reason}")

# Manual soil testing input
st.subheader("📝 Manual Soil Test Input")
st.markdown("Record manual soil test results to supplement sensor data")

with st.expander("Add Manual Test Results"):
    col1, col2 = st.columns(2)
    
    with col1:
        manual_ph = st.number_input("Manual pH Reading", min_value=4.0, max_value=9.0, value=6.5, step=0.1)
        manual_moisture = st.number_input("Manual Moisture (%)", min_value=0, max_value=100, value=50)
        
    with col2:
        manual_nitrogen = st.number_input("Manual Nitrogen (ppm)", min_value=0, max_value=100, value=25)
        test_location = st.text_input("Test Location", value="Field_A")
    
    if st.button("Save Manual Test Results"):
        # Save to database
        insert_sensor_reading('soil_ph', manual_ph, 'pH', test_location)
        insert_sensor_reading('soil_moisture', manual_moisture, '%', test_location)
        insert_sensor_reading('nitrogen', manual_nitrogen, 'ppm', test_location)
        
        st.success("Manual test results saved successfully!")
        st.rerun()

# Fertilization schedule
st.subheader("📅 Fertilization Schedule")

next_fertilization = datetime.now() + timedelta(days=7)

col1, col2 = st.columns(2)

with col1:
    st.info(f"**Next Recommended Fertilization:** {next_fertilization.strftime('%B %d, %Y')}")
    st.write("**Recommended NPK Ratio:** 10-10-10 (balanced)")
    st.write("**Application Rate:** 2-3 kg per 100 m²")

with col2:
    st.write("**Recent Fertilization History:**")
    st.write("• March 15: Organic compost applied")
    st.write("• March 10: Nitrogen fertilizer (20 kg)")
    st.write("• March 5: Phosphorus supplement")

# Export soil analysis report
if st.button("📊 Generate Soil Analysis Report"):
    report_data = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'soil_moisture': moisture,
        'soil_ph': ph,
        'nitrogen': nitrogen_val,
        'phosphorus': phosphorus_val,
        'potassium': potassium_val,
        'overall_health_score': overall_score,
        'recommendations': len(recommendations)
    }
    
    st.download_button(
        label="Download Soil Report (CSV)",
        data=pd.DataFrame([report_data]).to_csv(index=False),
        file_name=f"soil_analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )
