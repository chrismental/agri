import streamlit as st
import pandas as pd
from datetime import datetime
import sqlite3
from ai_service import analyze_pest_image
from database import DATABASE_PATH
import plotly.express as px

st.set_page_config(page_title="Pest Detection", page_icon="🐛", layout="wide")

st.title("🐛 AI-Powered Pest & Disease Detection")
st.markdown("### Upload crop images for intelligent pest and disease identification")

# Image upload section
st.subheader("📸 Upload Crop Image for Analysis")

uploaded_file = st.file_uploader(
    "Choose an image file",
    type=['png', 'jpg', 'jpeg'],
    help="Upload a clear image of your crops showing any suspected pest damage or disease symptoms"
)

col1, col2 = st.columns([2, 1])

with col1:
    if uploaded_file is not None:
        # Display the uploaded image
        st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)
        
        # Analyze button
        if st.button("🔍 Analyze Image with AI", type="primary"):
            with st.spinner("Analyzing image for pests and diseases..."):
                # Perform AI analysis
                analysis_result = analyze_pest_image(uploaded_file)
                
                # Store results in session state
                st.session_state['analysis_result'] = analysis_result
                st.session_state['analyzed_image'] = uploaded_file.name
                
                # Save to database
                conn = sqlite3.connect(DATABASE_PATH)
                cursor = conn.cursor()
                
                cursor.execute('''
                INSERT INTO pest_detections (image_path, detected_pest, confidence_score, location, recommended_action)
                VALUES (?, ?, ?, ?, ?)
                ''', (
                    uploaded_file.name,
                    analysis_result['pest_detected'],
                    analysis_result['confidence'],
                    'Field_A',
                    str(analysis_result['treatment_recommendations'])
                ))
                
                conn.commit()
                conn.close()
                
                st.success("Analysis completed successfully!")

with col2:
    st.markdown("**📋 Analysis Guidelines:**")
    st.info("""
    **For best results:**
    • Use clear, well-lit images
    • Focus on affected plant areas
    • Include leaves, stems, or fruits
    • Avoid blurry or dark photos
    • Multiple angles help accuracy
    """)
    
    st.markdown("**🔍 What we detect:**")
    st.write("• Common crop pests")
    st.write("• Plant diseases")
    st.write("• Nutrient deficiencies")
    st.write("• Environmental stress")

# Display analysis results
if 'analysis_result' in st.session_state:
    st.subheader("🎯 Analysis Results")
    
    result = st.session_state['analysis_result']
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        # Confidence gauge
        confidence = result['confidence']
        confidence_percent = confidence * 100
        
        if confidence >= 0.8:
            st.success(f"**High Confidence:** {confidence_percent:.1f}%")
        elif confidence >= 0.6:
            st.warning(f"**Medium Confidence:** {confidence_percent:.1f}%")
        else:
            st.error(f"**Low Confidence:** {confidence_percent:.1f}%")
        
        # Severity indicator
        severity = result['severity'].title()
        if severity == 'High':
            st.error(f"**Severity Level:** {severity}")
        elif severity == 'Medium':
            st.warning(f"**Severity Level:** {severity}")
        else:
            st.success(f"**Severity Level:** {severity}")
        
        # Detection result
        pest_detected = result['pest_detected']
        if pest_detected.lower() == 'no pests detected':
            st.success(f"**Detected:** {pest_detected}")
        else:
            st.warning(f"**Detected:** {pest_detected}")
    
    with col2:
        st.write("**📝 Description:**")
        st.write(result['description'])
        
        st.write("**🎯 Treatment Recommendations:**")
        for i, treatment in enumerate(result['treatment_recommendations'], 1):
            st.write(f"{i}. {treatment}")
        
        st.write("**🛡️ Prevention Tips:**")
        for i, tip in enumerate(result['prevention_tips'], 1):
            st.write(f"{i}. {tip}")

# Quick pest identification guide
st.subheader("📚 Common Pest & Disease Guide")

with st.expander("🐛 Common Pests"):
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("**🐛 Aphids**")
        st.write("• Small, soft-bodied insects")
        st.write("• Cluster on new growth")
        st.write("• Cause yellowing leaves")
        st.write("• Treatment: Neem oil, ladybugs")
        
        st.write("**🕷️ Spider Mites**")
        st.write("• Tiny red/yellow mites")
        st.write("• Fine webbing on leaves")
        st.write("• Stippled leaf appearance")
        st.write("• Treatment: Increase humidity")
    
    with col2:
        st.write("**🦗 Thrips**")
        st.write("• Small, slender insects")
        st.write("• Silver-bronze leaf spots")
        st.write("• Black specks (droppings)")
        st.write("• Treatment: Blue sticky traps")
        
        st.write("**🐛 Whiteflies**")
        st.write("• Small white flying insects")
        st.write("• Found under leaves")
        st.write("• Cause yellowing")
        st.write("• Treatment: Yellow sticky traps")
    
    with col3:
        st.write("**🐛 Caterpillars**")
        st.write("• Larvae of moths/butterflies")
        st.write("• Chew holes in leaves")
        st.write("• Visible droppings")
        st.write("• Treatment: Bt spray, handpicking")
        
        st.write("**🐛 Scale Insects**")
        st.write("• Small, oval, waxy bumps")
        st.write("• Attach to stems/leaves")
        st.write("• Cause yellowing")
        st.write("• Treatment: Rubbing alcohol")

with st.expander("🦠 Common Diseases"):
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("**🤢 Powdery Mildew**")
        st.write("• White powdery coating")
        st.write("• On leaves and stems")
        st.write("• Thrives in humid conditions")
        st.write("• Treatment: Fungicide spray")
        
        st.write("**🍂 Leaf Spot**")
        st.write("• Brown/black spots on leaves")
        st.write("• May have yellow halos")
        st.write("• Caused by bacteria/fungi")
        st.write("• Treatment: Remove affected leaves")
    
    with col2:
        st.write("**💀 Blight**")
        st.write("• Rapid browning/wilting")
        st.write("• Affects entire plant parts")
        st.write("• Spreads quickly in moisture")
        st.write("• Treatment: Copper fungicide")
        
        st.write("**🌿 Mosaic Virus**")
        st.write("• Mottled yellow-green pattern")
        st.write("• Distorted leaf growth")
        st.write("• Spread by insects")
        st.write("• Treatment: Remove infected plants")
    
    with col3:
        st.write("**🔗 Root Rot**")
        st.write("• Brown, mushy roots")
        st.write("• Wilting despite moist soil")
        st.write("• Caused by overwatering")
        st.write("• Treatment: Improve drainage")
        
        st.write("**🍃 Bacterial Wilt**")
        st.write("• Sudden wilting of plants")
        st.write("• Vascular browning")
        st.write("• Spread through wounds")
        st.write("• Treatment: Remove infected plants")

# Detection history
st.subheader("📊 Detection History & Analytics")

# Get detection history from database
conn = sqlite3.connect(DATABASE_PATH)
detection_df = pd.read_sql_query('''
    SELECT timestamp, detected_pest, confidence_score, location
    FROM pest_detections
    ORDER BY timestamp DESC
    LIMIT 20
''', conn)
conn.close()

if not detection_df.empty:
    # Recent detections table
    st.write("**Recent Detections:**")
    detection_df['timestamp'] = pd.to_datetime(detection_df['timestamp'])
    detection_df['confidence_score'] = (detection_df['confidence_score'] * 100).round(1)
    
    # Format the display
    display_df = detection_df.copy()
    display_df.columns = ['Date/Time', 'Pest/Disease Detected', 'Confidence %', 'Location']
    display_df['Date/Time'] = display_df['Date/Time'].dt.strftime('%Y-%m-%d %H:%M')
    
    st.dataframe(display_df, use_container_width=True)
    
    # Analytics charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Most common detections
        pest_counts = detection_df['detected_pest'].value_counts().head(10)
        if len(pest_counts) > 0:
            fig_pests = px.bar(
                x=pest_counts.values,
                y=pest_counts.index,
                orientation='h',
                title='Most Common Detections',
                labels={'x': 'Count', 'y': 'Pest/Disease'}
            )
            st.plotly_chart(fig_pests, use_container_width=True)
    
    with col2:
        # Detection confidence distribution
        fig_confidence = px.histogram(
            detection_df,
            x='confidence_score',
            nbins=20,
            title='Detection Confidence Distribution',
            labels={'confidence_score': 'Confidence Score', 'count': 'Number of Detections'}
        )
        st.plotly_chart(fig_confidence, use_container_width=True)
    
    # Timeline of detections
    if len(detection_df) > 1:
        detection_timeline = detection_df.groupby(detection_df['timestamp'].dt.date).size().reset_index()
        detection_timeline.columns = ['Date', 'Count']
        
        fig_timeline = px.line(
            detection_timeline,
            x='Date',
            y='Count',
            title='Detection Timeline',
            markers=True
        )
        st.plotly_chart(fig_timeline, use_container_width=True)

else:
    st.info("No detection history available. Upload and analyze images to build your detection database.")

# Treatment recommendations database
st.subheader("💊 Treatment Recommendations Database")

treatments = {
    'Organic Treatments': {
        'Neem Oil': 'Effective against aphids, mites, and soft-bodied insects',
        'Insecticidal Soap': 'Safe for most beneficial insects, controls aphids and mites',
        'Diatomaceous Earth': 'Controls crawling insects, apply when dry',
        'Bacillus thuringiensis (Bt)': 'Biological control for caterpillars and larvae',
        'Companion Planting': 'Use marigolds, basil, and other repellent plants'
    },
    'Biological Controls': {
        'Ladybugs': 'Natural predator of aphids and scale insects',
        'Predatory Mites': 'Control spider mites and thrips',
        'Parasitic Wasps': 'Target specific pest species',
        'Beneficial Nematodes': 'Control soil-dwelling pests',
        'Praying Mantis': 'General predator for various garden pests'
    },
    'Cultural Controls': {
        'Crop Rotation': 'Breaks pest life cycles and reduces disease pressure',
        'Sanitation': 'Remove plant debris and infected material',
        'Proper Spacing': 'Improves air circulation and reduces disease',
        'Water Management': 'Avoid overhead watering to reduce fungal diseases',
        'Trap Crops': 'Use plants that attract pests away from main crops'
    }
}

for category, treatments_dict in treatments.items():
    with st.expander(f"📖 {category}"):
        for treatment, description in treatments_dict.items():
            st.write(f"**{treatment}:** {description}")

# Integrated Pest Management (IPM) guide
st.subheader("🎯 Integrated Pest Management (IPM) Strategy")

st.info("""
**IPM Approach - The 4-Step Process:**

1. **🔍 Monitor & Identify**: Regular inspection and proper identification of pests and beneficial insects

2. **🚫 Prevention**: Use cultural practices, resistant varieties, and habitat modification

3. **⚖️ Threshold Decisions**: Take action only when pest populations exceed economic thresholds

4. **🎯 Targeted Treatment**: Use least-toxic methods first, progressing to stronger controls if needed
""")

# Quick action buttons
st.subheader("⚡ Quick Actions")

col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("📱 Schedule Inspection", use_container_width=True):
        st.success("Inspection scheduled for tomorrow morning")

with col2:
    if st.button("🛒 Order Treatment", use_container_width=True):
        st.info("Redirecting to supply ordering system...")

with col3:
    if st.button("📞 Contact Expert", use_container_width=True):
        st.info("Connecting with agricultural extension service...")

with col4:
    if st.button("📊 Generate Report", width='stretch'):
        if not detection_df.empty:
            st.download_button(
                label="Download Detection Report",
                data=detection_df.to_csv(index=False),
                file_name=f"pest_detection_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        else:
            st.warning("No detection data to export")

# Safety reminders
st.subheader("⚠️ Safety Reminders")
st.warning("""
**Important Safety Guidelines:**

• Always read and follow pesticide labels completely
• Wear appropriate protective equipment (PPE) when applying treatments
• Respect pre-harvest intervals and re-entry periods
• Keep treatments away from children and pets
• Consider beneficial insects and pollinators when choosing treatments
• Rotate treatment modes of action to prevent resistance
""")
