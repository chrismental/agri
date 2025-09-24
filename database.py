import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import numpy as np
import os

DATABASE_PATH = "smart_farming.db"

def init_database():
    """Initialize the SQLite database with required tables"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Sensor data table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sensor_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        sensor_type TEXT NOT NULL,
        value REAL NOT NULL,
        unit TEXT,
        location TEXT
    )
    ''')
    
    # Crop health table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS crop_health (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        crop_type TEXT NOT NULL,
        health_score REAL NOT NULL,
        growth_stage TEXT,
        location TEXT,
        notes TEXT
    )
    ''')
    
    # Irrigation events table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS irrigation_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        duration_minutes INTEGER NOT NULL,
        water_amount_liters REAL,
        location TEXT,
        trigger_reason TEXT
    )
    ''')
    
    # Farm activities table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS farm_activities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        activity_type TEXT NOT NULL,
        description TEXT,
        location TEXT,
        crop_type TEXT,
        quantity REAL,
        unit TEXT
    )
    ''')
    
    # Pest detection results table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS pest_detections (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        image_path TEXT,
        detected_pest TEXT,
        confidence_score REAL,
        location TEXT,
        recommended_action TEXT
    )
    ''')
    
    conn.commit()
    
    # Insert some initial data if tables are empty
    cursor.execute("SELECT COUNT(*) FROM sensor_data")
    if cursor.fetchone()[0] == 0:
        insert_initial_data(conn)
    
    conn.close()

def insert_initial_data(conn):
    """Insert initial sensor data for demonstration"""
    cursor = conn.cursor()
    
    # Generate data for the last 7 days
    start_date = datetime.now() - timedelta(days=7)
    
    for i in range(168):  # 7 days * 24 hours
        timestamp = start_date + timedelta(hours=i)
        
        # Soil moisture (20-80%)
        moisture = np.random.normal(45, 10)
        moisture = max(20, min(80, moisture))
        
        # Soil pH (5.5-7.5)
        ph = np.random.normal(6.5, 0.5)
        ph = max(5.5, min(7.5, ph))
        
        # Temperature (10-35°C)
        temp = np.random.normal(22, 5)
        temp = max(10, min(35, temp))
        
        # Humidity (30-90%)
        humidity = np.random.normal(60, 15)
        humidity = max(30, min(90, humidity))
        
        # Nitrogen levels (10-50 ppm)
        nitrogen = np.random.normal(30, 8)
        nitrogen = max(10, min(50, nitrogen))
        
        # Phosphorus levels (5-25 ppm)
        phosphorus = np.random.normal(15, 5)
        phosphorus = max(5, min(25, phosphorus))
        
        # Potassium levels (50-200 ppm)
        potassium = np.random.normal(125, 25)
        potassium = max(50, min(200, potassium))
        
        # Insert sensor readings
        sensor_data = [
            (timestamp, 'soil_moisture', moisture, '%', 'Field_A'),
            (timestamp, 'soil_ph', ph, 'pH', 'Field_A'),
            (timestamp, 'temperature', temp, '°C', 'Field_A'),
            (timestamp, 'humidity', humidity, '%', 'Field_A'),
            (timestamp, 'nitrogen', nitrogen, 'ppm', 'Field_A'),
            (timestamp, 'phosphorus', phosphorus, 'ppm', 'Field_A'),
            (timestamp, 'potassium', potassium, 'ppm', 'Field_A'),
        ]
        
        cursor.executemany('''
        INSERT INTO sensor_data (timestamp, sensor_type, value, unit, location)
        VALUES (?, ?, ?, ?, ?)
        ''', sensor_data)
    
    # Insert crop health data
    for i in range(7):  # Daily crop health records
        timestamp = start_date + timedelta(days=i)
        health_score = np.random.normal(7.5, 1.5)
        health_score = max(1, min(10, health_score))
        
        cursor.execute('''
        INSERT INTO crop_health (timestamp, crop_type, health_score, growth_stage, location)
        VALUES (?, ?, ?, ?, ?)
        ''', (timestamp, 'Tomatoes', health_score, 'Flowering', 'Field_A'))
    
    conn.commit()

def get_latest_sensor_data():
    """Get the latest sensor readings"""
    conn = sqlite3.connect(DATABASE_PATH)
    
    query = '''
    SELECT sensor_type, value, timestamp
    FROM sensor_data
    WHERE timestamp = (
        SELECT MAX(timestamp)
        FROM sensor_data s2
        WHERE s2.sensor_type = sensor_data.sensor_type
    )
    '''
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    if df.empty:
        return {}
    
    # Convert to dictionary
    latest_data = {}
    for _, row in df.iterrows():
        latest_data[row['sensor_type']] = row['value']
    
    # Calculate changes (mock data for demonstration)
    latest_data['moisture_change'] = np.random.uniform(-2, 2)
    latest_data['ph_change'] = np.random.uniform(-0.2, 0.2)
    latest_data['temp_change'] = np.random.uniform(-1, 1)
    
    return latest_data

def get_crop_health_summary():
    """Get crop health summary"""
    conn = sqlite3.connect(DATABASE_PATH)
    
    query = '''
    SELECT AVG(health_score) as avg_health
    FROM crop_health
    WHERE timestamp >= datetime('now', '-7 days')
    '''
    
    cursor = conn.cursor()
    cursor.execute(query)
    result = cursor.fetchone()
    
    conn.close()
    
    avg_health = result[0] if result[0] else 0
    health_change = np.random.uniform(-0.5, 0.5)  # Mock change
    
    return {
        'avg_health': avg_health,
        'health_change': health_change
    }

def get_sensor_history(sensor_type, days=7):
    """Get sensor data history"""
    conn = sqlite3.connect(DATABASE_PATH)
    
    query = '''
    SELECT timestamp, value
    FROM sensor_data
    WHERE sensor_type = ? AND timestamp >= datetime('now', '-{} days')
    ORDER BY timestamp
    '''.format(days)
    
    df = pd.read_sql_query(query, conn, params=[sensor_type])
    conn.close()
    
    return df

def insert_sensor_reading(sensor_type, value, unit, location):
    """Insert a new sensor reading"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
    INSERT INTO sensor_data (sensor_type, value, unit, location)
    VALUES (?, ?, ?, ?)
    ''', (sensor_type, value, unit, location))
    
    conn.commit()
    conn.close()

def get_irrigation_schedule():
    """Get irrigation schedule and recommendations"""
    latest_data = get_latest_sensor_data()
    moisture = latest_data.get('soil_moisture', 50)
    
    recommendations = []
    
    if moisture < 30:
        recommendations.append({
            'priority': 'High',
            'action': 'Immediate irrigation needed',
            'duration': 45,
            'reason': f'Soil moisture critically low ({moisture:.1f}%)'
        })
    elif moisture < 40:
        recommendations.append({
            'priority': 'Medium',
            'action': 'Schedule irrigation within 4 hours',
            'duration': 30,
            'reason': f'Soil moisture below optimal ({moisture:.1f}%)'
        })
    else:
        recommendations.append({
            'priority': 'Low',
            'action': 'No immediate irrigation needed',
            'duration': 0,
            'reason': f'Soil moisture adequate ({moisture:.1f}%)'
        })
    
    return recommendations

def record_farm_activity(activity_type, description, location, crop_type=None, quantity=None, unit=None):
    """Record a farm activity"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
    INSERT INTO farm_activities (activity_type, description, location, crop_type, quantity, unit)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', (activity_type, description, location, crop_type, quantity, unit))
    
    conn.commit()
    conn.close()

def get_farm_activities(days=30):
    """Get recent farm activities"""
    conn = sqlite3.connect(DATABASE_PATH)
    
    query = '''
    SELECT timestamp, activity_type, description, location, crop_type, quantity, unit
    FROM farm_activities
    WHERE timestamp >= datetime('now', '-{} days')
    ORDER BY timestamp DESC
    '''.format(days)
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    return df
