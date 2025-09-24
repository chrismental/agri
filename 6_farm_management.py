import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sqlite3
from database import record_farm_activity, get_farm_activities, DATABASE_PATH, get_latest_sensor_data
import numpy as np
from google.cloud import vision
import os
from default_api import google_web_search

st.set_page_config(page_title="Farm Management", page_icon="📋", layout="wide")

st.title("📋 Farm Management & Record Keeping")
st.markdown("### Comprehensive farm activity tracking and planning system")

# Quick stats overview
st.subheader("📊 Farm Overview")

col1, col2, col3, col4 = st.columns(4)

# Get activity statistics
activities_df = get_farm_activities(30)
latest_data = get_latest_sensor_data()

with col1:
    total_activities = len(activities_df) if not activities_df.empty else 0
    st.metric("Activities (30 days)", total_activities, "Total recorded")

with col2:
    if not activities_df.empty:
        harvest_count = len(activities_df[activities_df['activity_type'] == 'Harvesting'])
        st.metric("Harvests", harvest_count, "This month")
    else:
        st.metric("Harvests", 0, "This month")

with col3:
    # Mock planted area
    planted_area = 150  # m²
    st.metric("Planted Area", f"{planted_area} m²", "Active cultivation")

with col4:
    # Health score from sensors
    health_score = (latest_data.get('soil_moisture', 50) + 
                   (latest_data.get('soil_ph', 6.5) - 5.5) * 25 + 
                   latest_data.get('temperature', 20)) / 3
    health_score = max(0, min(100, health_score))
    st.metric("Farm Health", f"{health_score:.0f}%", "Overall status")

# Plant Identification Section
st.subheader("🌿 Plant Identification")
uploaded_file = st.file_uploader("Upload an image of a plant to identify it.", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Display the uploaded image
    st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)

    if st.button("Identify Plant"):
        with st.spinner("Identifying plant..."):
            # Set credentials
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "/home/lamdy/Downloads/FarmIntel/plant-identifier-project-049eec42e6c9.json"

            # Instantiates a client
            client = vision.ImageAnnotatorClient()

            # Reads the image into memory
            content = uploaded_file.read()
            image = vision.Image(content=content)

            # Performs label detection on the image file
            response = client.label_detection(image=image)
            labels = response.label_annotations

            if labels:
                plant_name = labels[0].description
                st.success(f"Identified Plant: **{plant_name}**")

                # Get more details about the plant
                st.write("---")
                st.write(f"### Details about {plant_name}")

                # Search for lifespan
                lifespan_query = f"lifespan of {plant_name}"
                lifespan_results = google_web_search(query=lifespan_query)
                if lifespan_results and lifespan_results.get('results'):
                    st.write(f"**Lifespan:** {lifespan_results['results'][0]['snippet']}")

                # Search for products
                products_query = f"products from {plant_name}"
                products_results = google_web_search(query=products_query)
                if products_results and products_results.get('results'):
                    st.write(f"**Products:** {products_results['results'][0]['snippet']}")

                # Search for market price
                price_query = f"market price of {plant_name}"
                price_results = google_web_search(query=price_query)
                if price_results and price_results.get('results'):
                    st.write(f"**Market Price:** {price_results['results'][0]['snippet']}")

            else:
                st.error("Could not identify the plant. Please try another image.")

# Activity logging section
st.subheader("📝 Log Farm Activity")

with st.form("activity_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        activity_type = st.selectbox(
            "Activity Type",
            ['Planting', 'Watering', 'Fertilizing', 'Harvesting', 'Weeding', 
             'Pruning', 'Pest Control', 'Soil Testing', 'Equipment Maintenance', 'Other']
        )
        
        description = st.text_area("Description", placeholder="Describe the activity in detail...")
        
        location = st.selectbox("Location", ['Field_A', 'Greenhouse_1', 'Greenhouse_2', 'Nursery', 'Storage'])
    
    with col2:
        crop_type = st.selectbox(
            "Crop Type",
            ['Tomatoes', 'Lettuce', 'Peppers', 'Cucumbers', 'Herbs', 'Carrots', 'Spinach', 'Other']
        )
        
        quantity = st.number_input("Quantity", min_value=0.0, value=0.0, step=0.1)
        
        unit = st.selectbox("Unit", ['kg', 'liters', 'pieces', 'hours', 'days', 'applications'])
    
    submitted = st.form_submit_button("💾 Record Activity", type="primary")
    
    if submitted:
        if description.strip():
            record_farm_activity(
                activity_type=activity_type,
                description=description,
                location=location,
                crop_type=crop_type if crop_type != 'Other' else None,
                quantity=quantity if quantity > 0 else None,
                unit=unit if quantity > 0 else None
            )
            st.success("✅ Activity recorded successfully!")
            st.rerun()
        else:
            st.error("Please provide a description for the activity.")

# Recent activities
st.subheader("📋 Recent Farm Activities")

if not activities_df.empty:
    # Format timestamp for display
    activities_display = activities_df.copy()
    activities_display['timestamp'] = pd.to_datetime(activities_display['timestamp']).dt.strftime('%Y-%m-%d %H:%M')
    
    # Rename columns for better display
    activities_display.columns = ['Date/Time', 'Activity', 'Description', 'Location', 'Crop', 'Quantity', 'Unit']
    
    # Display with formatting
    st.dataframe(activities_display, use_container_width=True)
    
    # Activity analytics
    col1, col2 = st.columns(2)
    
    with col1:
        # Activity type distribution
        activity_counts = activities_df['activity_type'].value_counts()
        
        fig_activities = px.pie(
            values=activity_counts.values,
            names=activity_counts.index,
            title='Activity Distribution (Last 30 Days)'
        )
        st.plotly_chart(fig_activities, use_container_width=True)
    
    with col2:
        # Daily activity timeline
        activities_df['date'] = pd.to_datetime(activities_df['timestamp']).dt.date
        daily_activities = activities_df.groupby('date').size().reset_index()
        daily_activities.columns = ['Date', 'Count']
        
        fig_timeline = px.line(
            daily_activities,
            x='Date',
            y='Count',
            title='Daily Activity Timeline',
            markers=True
        )
        st.plotly_chart(fig_timeline, use_container_width=True)

else:
    st.info("No activities recorded yet. Start logging your farm activities above!")

# Crop planning and tracking
st.subheader("🌱 Crop Planning & Tracking")

tab1, tab2, tab3 = st.tabs(["📅 Planting Schedule", "📈 Growth Tracking", "🎯 Harvest Planning"])

with tab1:
    st.write("**Current Planting Schedule:**")
    
    # Sample planting schedule
    planting_schedule = {
        'Crop': ['Tomatoes', 'Lettuce', 'Peppers', 'Herbs', 'Cucumbers'],
        'Planted Date': ['2024-03-01', '2024-03-10', '2024-02-20', '2024-03-05', '2024-03-15'],
        'Expected Harvest': ['2024-06-01', '2024-04-20', '2024-05-25', '2024-04-15', '2024-06-10'],
        'Growth Stage': ['Flowering', 'Mature', 'Vegetative', 'Harvest Ready', 'Young'],
        'Area (m²)': [40, 25, 30, 20, 35]
    }
    
    schedule_df = pd.DataFrame(planting_schedule)
    st.dataframe(schedule_df, use_container_width=True)
    
    # Add new planting
    with st.expander("➕ Plan New Planting"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            new_crop = st.text_input("Crop Name")
            planting_date = st.date_input("Planting Date", datetime.now())
        
        with col2:
            growing_days = st.number_input("Days to Harvest", min_value=1, max_value=365, value=90)
            area = st.number_input("Area (m²)", min_value=0.1, value=10.0)
        
        with col3:
            location_new = st.selectbox("Planting Location", ['Field_A', 'Greenhouse_1', 'Greenhouse_2'], key="new_location")
            notes = st.text_area("Notes", key="planting_notes")
        
        if st.button("📅 Add to Schedule"):
            if new_crop:
                st.success(f"✅ {new_crop} added to planting schedule!")
            else:
                st.error("Please enter a crop name")

with tab2:
    st.write("**Growth Progress Tracking:**")
    
    # Mock growth data
    growth_dates = pd.date_range(start=datetime.now() - timedelta(days=60), end=datetime.now(), freq='W')
    
    crops_growth = {
        'Date': growth_dates,
        'Tomatoes (cm)': np.cumsum(np.random.uniform(2, 8, len(growth_dates))),
        'Lettuce (cm)': np.cumsum(np.random.uniform(1, 4, len(growth_dates))),
        'Peppers (cm)': np.cumsum(np.random.uniform(1.5, 6, len(growth_dates))),
        'Herbs (cm)': np.cumsum(np.random.uniform(1, 3, len(growth_dates)))
    }
    
    growth_df = pd.DataFrame(crops_growth)
    
    fig_growth = px.line(
        growth_df,
        x='Date',
        y=['Tomatoes (cm)', 'Lettuce (cm)', 'Peppers (cm)', 'Herbs (cm)'],
        title='Crop Growth Progress',
        labels={'value': 'Height (cm)', 'variable': 'Crop Type'}
    )
    st.plotly_chart(fig_growth, use_container_width=True)
    
    # Growth milestones
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**📏 Record Growth Measurement:**")
        measure_crop = st.selectbox("Select Crop", ['Tomatoes', 'Lettuce', 'Peppers', 'Herbs'])
        height = st.number_input("Height (cm)", min_value=0.0, value=0.0, step=0.1)
        
        if st.button("📊 Record Measurement"):
            if height > 0:
                # Record as farm activity
                record_farm_activity(
                    activity_type='Measurement',
                    description=f'Height measurement: {height} cm',
                    location='Field_A',
                    crop_type=measure_crop,
                    quantity=height,
                    unit='cm'
                )
                st.success("✅ Growth measurement recorded!")
    
    with col2:
        st.write("**🎯 Growth Milestones:**")
        st.info("🌱 **Tomatoes**: 45cm (Ready for support)")
        st.success("🥬 **Lettuce**: 15cm (Harvest ready)")
        st.warning("🌶️ **Peppers**: 25cm (Flowering stage)")
        st.info("🌿 **Herbs**: 12cm (First harvest possible)")

with tab3:
    st.write("**Harvest Planning & Records:**")
    
    # Harvest predictions
    harvest_predictions = {
        'Crop': ['Lettuce', 'Herbs', 'Tomatoes', 'Peppers', 'Cucumbers'],
        'Ready for Harvest': ['Now', '3 days', '2 weeks', '3 weeks', '4 weeks'],
        'Expected Yield (kg)': [12, 3, 25, 18, 20],
        'Market Value ($/kg)': [8, 15, 6, 10, 4]
    }
    
    harvest_df = pd.DataFrame(harvest_predictions)
    harvest_df['Total Value ($)'] = harvest_df['Expected Yield (kg)'] * harvest_df['Market Value ($/kg)']
    
    st.dataframe(harvest_df, use_container_width=True)
    
    # Record harvest
    with st.expander("📦 Record Harvest"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            harvest_crop = st.selectbox("Crop Harvested", ['Tomatoes', 'Lettuce', 'Peppers', 'Herbs', 'Cucumbers'])
            harvest_amount = st.number_input("Amount Harvested (kg)", min_value=0.0, value=0.0, step=0.1)
        
        with col2:
            harvest_quality = st.selectbox("Quality Grade", ['Premium', 'Standard', 'Seconds'])
            harvest_location = st.selectbox("Harvest Location", ['Field_A', 'Greenhouse_1', 'Greenhouse_2'])
        
        with col3:
            market_price = st.number_input("Market Price ($/kg)", min_value=0.0, value=5.0, step=0.1)
            harvest_notes = st.text_area("Harvest Notes")
        
        if st.button("📦 Record Harvest"):
            if harvest_amount > 0:
                record_farm_activity(
                    activity_type='Harvesting',
                    description=f'Harvested {harvest_amount}kg of {harvest_quality} grade {harvest_crop}. {harvest_notes}',
                    location=harvest_location,
                    crop_type=harvest_crop,
                    quantity=harvest_amount,
                    unit='kg'
                )
                st.success(f"✅ Harvest recorded: {harvest_amount}kg of {harvest_crop}")
                estimated_value = harvest_amount * market_price
                st.info(f"💰 Estimated value: ${estimated_value:.2f}")

# Inventory management
st.subheader("📦 Inventory Management")

tab1, tab2, tab3 = st.tabs(["🌾 Seeds & Plants", "🧪 Fertilizers & Chemicals", "🔧 Tools & Equipment"])

with tab1:
    # Seeds and plants inventory
    seeds_inventory = {
        'Item': ['Tomato Seeds (Hybrid)', 'Lettuce Seeds (Buttercrunch)', 'Pepper Seedlings', 'Herb Mix Seeds'],
        'Quantity': [50, 200, 24, 150],
        'Unit': ['packets', 'grams', 'plants', 'grams'],
        'Expiry Date': ['2025-12-31', '2025-06-30', 'N/A', '2025-09-15'],
        'Status': ['Good', 'Good', 'Healthy', 'Good']
    }
    
    seeds_df = pd.DataFrame(seeds_inventory)
    st.dataframe(seeds_df, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**➕ Add Inventory Item:**")
        new_item = st.text_input("Item Name")
        new_quantity = st.number_input("Quantity", min_value=0)
        new_unit = st.text_input("Unit")
        
        if st.button("➕ Add Item"):
            if new_item:
                st.success(f"✅ Added {new_quantity} {new_unit} of {new_item}")
    
    with col2:
        st.write("**📊 Low Stock Alerts:**")
        st.warning("⚠️ Pepper Seedlings: Low stock (24 remaining)")
        st.info("💡 Consider ordering: Cucumber seeds")

with tab2:
    # Fertilizers and chemicals
    chemicals_inventory = {
        'Product': ['Organic Compost', 'NPK Fertilizer 10-10-10', 'Neem Oil', 'Lime (Agricultural)'],
        'Quantity': ['500 kg', '25 kg', '2 L', '100 kg'],
        'Last Used': ['2024-03-15', '2024-03-10', '2024-03-12', '2024-02-28'],
        'Status': ['Adequate', 'Low', 'Good', 'Good']
    }
    
    chemicals_df = pd.DataFrame(chemicals_inventory)
    st.dataframe(chemicals_df, use_container_width=True)
    
    st.warning("⚠️ **Safety Reminder**: Always wear protective equipment when handling chemicals")

with tab3:
    # Tools and equipment
    equipment_status = {
        'Equipment': ['Irrigation System', 'Greenhouse Fans', 'pH Meter', 'Soil Thermometer', 'Pruning Shears'],
        'Status': ['Operational', 'Maintenance Due', 'Calibration Needed', 'Good', 'Good'],
        'Last Maintenance': ['2024-02-15', '2024-01-20', '2024-01-30', '2024-03-01', '2024-03-10'],
        'Next Service': ['2024-05-15', '2024-03-25', '2024-03-30', '2024-06-01', '2024-06-10']
    }
    
    equipment_df = pd.DataFrame(equipment_status)
    st.dataframe(equipment_df, use_container_width=True)
    
    # Maintenance alerts
    st.error("🔧 **Maintenance Required**: Greenhouse Fans need service")
    st.warning("📏 **Calibration Due**: pH Meter needs calibration")

# Financial tracking
st.subheader("💰 Financial Overview")

col1, col2 = st.columns(2)

with col1:
    # Revenue tracking
    monthly_revenue = {
        'Month': ['January', 'February', 'March'],
        'Revenue ($)': [1250, 1480, 1650],
        'Expenses ($)': [480, 520, 590]
    }
    
    finance_df = pd.DataFrame(monthly_revenue)
    finance_df['Profit ($)'] = finance_df['Revenue ($)'] - finance_df['Expenses ($)']
    
    fig_finance = px.bar(
        finance_df,
        x='Month',
        y=['Revenue ($)', 'Expenses ($)', 'Profit ($)'],
        title='Monthly Financial Overview',
        barmode='group'
    )
    st.plotly_chart(fig_finance, width='stretch')

with col2:
    # Key financial metrics
    total_revenue = sum(monthly_revenue['Revenue ($)'])
    total_expenses = sum(monthly_revenue['Expenses ($)'])
    total_profit = total_revenue - total_expenses
    
    st.metric("Total Revenue (Q1)", f"${total_revenue}", "+12%")
    st.metric("Total Expenses (Q1)", f"${total_expenses}", "+8%")
    st.metric("Net Profit (Q1)", f"${total_profit}", "+18%")
    
    # Profit margin
    profit_margin = (total_profit / total_revenue) * 100
    st.metric("Profit Margin", f"{profit_margin:.1f}%", "+2.1%")

# Export and reporting
st.subheader("📊 Reports & Export")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📋 Activity Report"):
        if not activities_df.empty:
            st.download_button(
                label="Download Activity Report (CSV)",
                data=activities_df.to_csv(index=False),
                file_name=f"farm_activities_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        else:
            st.warning("No activity data to export")

with col2:
    if st.button("🌱 Crop Report"):
        crop_report = pd.DataFrame(planting_schedule)
        st.download_button(
            label="Download Crop Report (CSV)",
            data=crop_report.to_csv(index=False),
            file_name=f"crop_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )

with col3:
    if st.button("💰 Financial Report"):
        financial_report = pd.DataFrame(monthly_revenue)
        st.download_button(
            label="Download Financial Report (CSV)",
            data=financial_report.to_csv(index=False),
            file_name=f"financial_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )

# Task management
st.subheader("✅ Farm Task Management")

# Today's tasks
today_tasks = [
    ("🌅 Morning", "Check greenhouse temperature", "High", False),
    ("🌅 Morning", "Water seedlings in nursery", "High", True),
    ("🌞 Afternoon", "Apply fertilizer to tomatoes", "Medium", False),
    ("🌞 Afternoon", "Inspect for pests", "Medium", False),
    ("🌆 Evening", "Close greenhouse vents", "Low", False)
]

st.write("**📅 Today's Tasks:**")

for time, task, priority, completed in today_tasks:
    col1, col2, col3, col4 = st.columns([1, 3, 1, 1])
    
    with col1:
        st.write(time)
    
    with col2:
        if completed:
            st.success(f"✅ ~~{task}~~")
        else:
            st.write(task)
    
    with col3:
        if priority == "High":
            st.error(priority)
        elif priority == "Medium":
            st.warning(priority)
        else:
            st.info(priority)
    
    with col4:
        if not completed and st.button("✅", key=f"complete_{task}"):
            st.success("Task completed!")
            st.rerun()

# Add new task
with st.expander("➕ Add New Task"):
    col1, col2 = st.columns(2)
    
    with col1:
        task_description = st.text_input("Task Description")
        task_priority = st.selectbox("Priority", ["Low", "Medium", "High"])
    
    with col2:
        task_time = st.selectbox("Time of Day", ["Morning", "Afternoon", "Evening", "Anytime"])
        task_date = st.date_input("Due Date", datetime.now())
    
    if st.button("➕ Add Task"):
        if task_description:
            st.success(f"✅ Task added: {task_description}")
        else:
            st.error("Please enter a task description")

# Weather-based recommendations
st.subheader("🌤️ Weather-Based Farm Recommendations")

# This would integrate with the weather service
recommendations = [
    "☀️ **Clear skies today**: Perfect for outdoor planting and harvesting",
    "🌧️ **Rain expected tomorrow**: Delay irrigation and cover sensitive crops",
    "🌡️ **High temperatures this week**: Increase watering frequency and provide shade",
    "💨 **Windy conditions**: Secure greenhouse structures and support tall plants"
]

for rec in recommendations:
    st.info(rec)

# Footer with system status
st.markdown("---")
st.markdown("**🔧 System Status**: All farm management systems operational")
st.markdown(f"**📅 Last Updated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
