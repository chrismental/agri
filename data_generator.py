import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import sqlite3
from database import DATABASE_PATH

def generate_realistic_sensor_data(days=30):
    """
    Generate realistic sensor data for demonstration purposes
    This simulates IoT sensor readings over time
    """
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Clear existing data
    cursor.execute("DELETE FROM sensor_data")
    
    start_date = datetime.now() - timedelta(days=days)
    
    # Generate hourly data
    for hour in range(days * 24):
        timestamp = start_date + timedelta(hours=hour)
        
        # Add some seasonal variation
        day_of_year = timestamp.timetuple().tm_yday
        seasonal_factor = np.sin(2 * np.pi * day_of_year / 365)
        
        # Daily temperature cycle
        hour_of_day = timestamp.hour
        daily_temp_cycle = np.sin(2 * np.pi * (hour_of_day - 6) / 24)
        
        # Base values with realistic variations
        base_temp = 22 + 5 * seasonal_factor + 3 * daily_temp_cycle
        temperature = base_temp + np.random.normal(0, 2)
        temperature = max(5, min(40, temperature))
        
        # Soil moisture (decreases over time without irrigation, spikes with rain)
        base_moisture = 50 + np.random.normal(0, 5)
        # Add random irrigation events
        if np.random.random() < 0.02:  # 2% chance of irrigation per hour
            base_moisture += np.random.uniform(15, 25)
        # Natural moisture loss
        moisture_loss = np.random.uniform(0.1, 0.3)
        soil_moisture = max(15, min(85, base_moisture - moisture_loss))
        
        # Soil pH (relatively stable)
        soil_ph = 6.5 + np.random.normal(0, 0.3)
        soil_ph = max(5.0, min(8.0, soil_ph))
        
        # Humidity (inversely related to temperature)
        humidity = 80 - (temperature - 15) * 1.5 + np.random.normal(0, 10)
        humidity = max(20, min(95, humidity))
        
        # Nutrient levels (decrease over time, spike with fertilization)
        base_nitrogen = 25 + np.random.normal(0, 3)
        if np.random.random() < 0.01:  # 1% chance of fertilization
            base_nitrogen += np.random.uniform(10, 20)
        nitrogen = max(5, min(50, base_nitrogen))
        
        base_phosphorus = 15 + np.random.normal(0, 2)
        if np.random.random() < 0.01:
            base_phosphorus += np.random.uniform(5, 15)
        phosphorus = max(3, min(30, base_phosphorus))
        
        base_potassium = 120 + np.random.normal(0, 10)
        if np.random.random() < 0.01:
            base_potassium += np.random.uniform(30, 60)
        potassium = max(50, min(250, base_potassium))
        
        # Light intensity (depends on time of day and season)
        if 6 <= hour_of_day <= 18:  # Daylight hours
            light_intensity = 800 + 200 * seasonal_factor + 300 * np.sin(np.pi * (hour_of_day - 6) / 12)
            light_intensity = max(0, light_intensity + np.random.normal(0, 100))
        else:
            light_intensity = np.random.uniform(0, 50)  # Moonlight/artificial light
        
        # CO2 levels (higher at night, lower during day due to photosynthesis)
        co2_base = 400 - 50 * np.sin(np.pi * (hour_of_day - 6) / 12)
        co2_level = max(300, co2_base + np.random.normal(0, 20))
        
        # Insert data
        sensor_readings = [
            (timestamp, 'soil_moisture', soil_moisture, '%', 'Field_A'),
            (timestamp, 'soil_ph', soil_ph, 'pH', 'Field_A'),
            (timestamp, 'temperature', temperature, '°C', 'Field_A'),
            (timestamp, 'humidity', humidity, '%', 'Field_A'),
            (timestamp, 'nitrogen', nitrogen, 'ppm', 'Field_A'),
            (timestamp, 'phosphorus', phosphorus, 'ppm', 'Field_A'),
            (timestamp, 'potassium', potassium, 'ppm', 'Field_A'),
            (timestamp, 'light_intensity', light_intensity, 'lux', 'Field_A'),
            (timestamp, 'co2_level', co2_level, 'ppm', 'Field_A')
        ]
        
        cursor.executemany('''
        INSERT INTO sensor_data (timestamp, sensor_type, value, unit, location)
        VALUES (?, ?, ?, ?, ?)
        ''', sensor_readings)
    
    conn.commit()
    conn.close()
    print(f"Generated {days * 24 * 9} sensor readings for {days} days")

def generate_crop_health_data(days=30):
    """Generate realistic crop health data"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Clear existing data
    cursor.execute("DELETE FROM crop_health")
    
    start_date = datetime.now() - timedelta(days=days)
    
    crop_types = ['Tomatoes', 'Lettuce', 'Peppers', 'Cucumbers', 'Herbs']
    growth_stages = ['Seedling', 'Vegetative', 'Flowering', 'Fruiting', 'Harvest']
    
    for day in range(days):
        timestamp = start_date + timedelta(days=day)
        
        for crop in crop_types:
            # Health score trends over growth cycle
            base_health = 7.5 + np.random.normal(0, 1)
            
            # Add growth stage influence
            stage = growth_stages[min(day // 7, len(growth_stages) - 1)]
            if stage == 'Flowering':
                base_health += 0.5
            elif stage == 'Fruiting':
                base_health += 1.0
            elif stage == 'Harvest':
                base_health -= 0.5
            
            health_score = max(1, min(10, base_health))
            
            cursor.execute('''
            INSERT INTO crop_health (timestamp, crop_type, health_score, growth_stage, location, notes)
            VALUES (?, ?, ?, ?, ?, ?)
            ''', (timestamp, crop, health_score, stage, 'Field_A', f'Regular monitoring of {crop}'))
    
    conn.commit()
    conn.close()
    print(f"Generated crop health data for {len(crop_types)} crops over {days} days")

def generate_farm_activities(days=30):
    """Generate realistic farm activity records"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Clear existing data
    cursor.execute("DELETE FROM farm_activities")
    
    start_date = datetime.now() - timedelta(days=days)
    
    activities = [
        ('Planting', 'Seeded new crop rows'),
        ('Watering', 'Manual irrigation'),
        ('Fertilizing', 'Applied organic fertilizer'),
        ('Harvesting', 'Collected ripe produce'),
        ('Weeding', 'Removed weeds from crop area'),
        ('Pruning', 'Trimmed plant growth'),
        ('Pest Control', 'Applied organic pesticide'),
        ('Soil Testing', 'Collected soil samples')
    ]
    
    crop_types = ['Tomatoes', 'Lettuce', 'Peppers', 'Cucumbers', 'Herbs']
    
    for day in range(days):
        timestamp = start_date + timedelta(days=day)
        
        # Random number of activities per day (0-3)
        num_activities = np.random.poisson(0.8)
        
        for _ in range(num_activities):
            activity_type, description = activities[np.random.randint(len(activities))]
            crop_type = np.random.choice(crop_types)
            
            # Add some realistic quantities
            if activity_type == 'Harvesting':
                quantity = np.random.uniform(2, 15)
                unit = 'kg'
            elif activity_type == 'Fertilizing':
                quantity = np.random.uniform(1, 5)
                unit = 'liters'
            elif activity_type == 'Watering':
                quantity = np.random.uniform(50, 200)
                unit = 'liters'
            else:
                quantity = None
                unit = None
            
            cursor.execute('''
            INSERT INTO farm_activities (timestamp, activity_type, description, location, crop_type, quantity, unit)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (timestamp, activity_type, description, 'Field_A', crop_type, quantity, unit))
    
    conn.commit()
    conn.close()
    print(f"Generated farm activity records for {days} days")

if __name__ == "__main__":
    print("Generating comprehensive farm data...")
    generate_realistic_sensor_data(30)
    generate_crop_health_data(30)
    generate_farm_activities(30)
    print("Data generation completed!")
