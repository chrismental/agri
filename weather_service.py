import requests
import os
from datetime import datetime, timedelta
import json

def get_weather_forecast():
    """
    Get weather forecast data from OpenWeatherMap API
    Returns current weather and 7-day forecast
    """
    api_key = os.getenv("OPENWEATHER_API_KEY", "demo_key")
    
    # Default coordinates (can be made configurable)
    lat = 40.7128  # New York City coordinates as default
    lon = -74.0060
    
    try:
        # Current weather
        current_url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        
        # 7-day forecast
        forecast_url = f"https://api.openweathermap.org/data/2.5/onecall?lat={lat}&lon={lon}&appid={api_key}&units=metric&exclude=minutely,alerts"
        
        # If API key is demo/invalid, return mock data
        if api_key == "demo_key":
            return get_mock_weather_data()
        
        current_response = requests.get(current_url, timeout=10)
        forecast_response = requests.get(forecast_url, timeout=10)
        
        if current_response.status_code == 200 and forecast_response.status_code == 200:
            current_data = current_response.json()
            forecast_data = forecast_response.json()
            
            return parse_weather_data(current_data, forecast_data)
        else:
            # Fallback to mock data if API fails
            return get_mock_weather_data()
            
    except Exception as e:
        print(f"Weather API error: {e}")
        return get_mock_weather_data()

def parse_weather_data(current_data, forecast_data):
    """Parse API response data into standardized format"""
    
    # Current weather
    current = {
        'temperature': round(current_data['main']['temp'], 1),
        'humidity': current_data['main']['humidity'],
        'pressure': current_data['main']['pressure'],
        'description': current_data['weather'][0]['description'].title(),
        'wind_speed': round(current_data['wind']['speed'] * 3.6, 1),  # Convert m/s to km/h
        'clouds': current_data['clouds']['all'],
        'visibility': round(current_data.get('visibility', 10000) / 1000, 1),  # Convert to km
        'uv_index': forecast_data['current'].get('uvi', 0),
        'rain_probability': forecast_data['hourly'][0].get('pop', 0) * 100
    }
    
    # 7-day forecast
    daily_forecast = []
    for day in forecast_data['daily'][:7]:
        daily_forecast.append({
            'date': datetime.fromtimestamp(day['dt']).strftime('%Y-%m-%d'),
            'day_name': datetime.fromtimestamp(day['dt']).strftime('%A'),
            'temp_max': round(day['temp']['max'], 1),
            'temp_min': round(day['temp']['min'], 1),
            'humidity': day['humidity'],
            'description': day['weather'][0]['description'].title(),
            'rain_probability': round(day.get('pop', 0) * 100),
            'wind_speed': round(day['wind_speed'] * 3.6, 1),
            'uv_index': round(day['uvi'], 1)
        })
    
    # Hourly forecast for next 24 hours
    hourly_forecast = []
    for hour in forecast_data['hourly'][:24]:
        hourly_forecast.append({
            'time': datetime.fromtimestamp(hour['dt']).strftime('%H:%M'),
            'temperature': round(hour['temp'], 1),
            'humidity': hour['humidity'],
            'rain_probability': round(hour.get('pop', 0) * 100),
            'description': hour['weather'][0]['description'].title()
        })
    
    return {
        'current': current,
        'daily': daily_forecast,
        'hourly': hourly_forecast
    }

def get_mock_weather_data():
    """Return mock weather data when API is unavailable"""
    import random
    
    current = {
        'temperature': round(random.uniform(18, 28), 1),
        'humidity': random.randint(45, 75),
        'pressure': random.randint(1010, 1025),
        'description': random.choice(['Partly Cloudy', 'Sunny', 'Overcast', 'Light Rain']),
        'wind_speed': round(random.uniform(5, 15), 1),
        'clouds': random.randint(20, 80),
        'visibility': round(random.uniform(8, 15), 1),
        'uv_index': round(random.uniform(3, 8), 1),
        'rain_probability': random.randint(10, 40)
    }
    
    daily_forecast = []
    for i in range(7):
        date = datetime.now() + timedelta(days=i)
        daily_forecast.append({
            'date': date.strftime('%Y-%m-%d'),
            'day_name': date.strftime('%A'),
            'temp_max': round(random.uniform(22, 30), 1),
            'temp_min': round(random.uniform(15, 22), 1),
            'humidity': random.randint(40, 80),
            'description': random.choice(['Sunny', 'Partly Cloudy', 'Cloudy', 'Light Rain', 'Thunderstorms']),
            'rain_probability': random.randint(0, 60),
            'wind_speed': round(random.uniform(5, 20), 1),
            'uv_index': round(random.uniform(2, 9), 1)
        })
    
    hourly_forecast = []
    for i in range(24):
        time = datetime.now() + timedelta(hours=i)
        hourly_forecast.append({
            'time': time.strftime('%H:%M'),
            'temperature': round(random.uniform(18, 28), 1),
            'humidity': random.randint(40, 80),
            'rain_probability': random.randint(0, 50),
            'description': random.choice(['Clear', 'Partly Cloudy', 'Cloudy', 'Light Rain'])
        })
    
    return {
        'current': current,
        'daily': daily_forecast,
        'hourly': hourly_forecast
    }

def get_farming_recommendations(weather_data):
    """Generate farming recommendations based on weather conditions"""
    if not weather_data:
        return []
    
    recommendations = []
    current = weather_data.get('current', {})
    
    # Temperature recommendations
    temp = current.get('temperature', 20)
    if temp > 30:
        recommendations.append({
            'type': 'warning',
            'title': 'High Temperature Alert',
            'message': f'Temperature is {temp}°C. Increase irrigation frequency and provide shade for sensitive crops.',
            'priority': 'high'
        })
    elif temp < 10:
        recommendations.append({
            'type': 'warning',
            'title': 'Low Temperature Alert',
            'message': f'Temperature is {temp}°C. Protect crops from frost and consider greenhouse heating.',
            'priority': 'high'
        })
    
    # Rain recommendations
    rain_prob = current.get('rain_probability', 0)
    if rain_prob > 70:
        recommendations.append({
            'type': 'info',
            'title': 'High Rain Probability',
            'message': f'{rain_prob}% chance of rain. Reduce irrigation and ensure proper drainage.',
            'priority': 'medium'
        })
    elif rain_prob < 10:
        recommendations.append({
            'type': 'info',
            'title': 'Low Rain Expected',
            'message': f'Only {rain_prob}% chance of rain. Monitor soil moisture and prepare for irrigation.',
            'priority': 'medium'
        })
    
    # Wind recommendations
    wind_speed = current.get('wind_speed', 0)
    if wind_speed > 25:
        recommendations.append({
            'type': 'warning',
            'title': 'Strong Wind Alert',
            'message': f'Wind speed is {wind_speed} km/h. Secure greenhouse structures and support tall plants.',
            'priority': 'high'
        })
    
    # UV recommendations
    uv_index = current.get('uv_index', 0)
    if uv_index > 7:
        recommendations.append({
            'type': 'info',
            'title': 'High UV Index',
            'message': f'UV index is {uv_index}. Provide shade for sensitive crops and workers.',
            'priority': 'medium'
        })
    
    # Humidity recommendations
    humidity = current.get('humidity', 50)
    if humidity > 80:
        recommendations.append({
            'type': 'warning',
            'title': 'High Humidity',
            'message': f'Humidity is {humidity}%. Monitor for fungal diseases and improve ventilation.',
            'priority': 'medium'
        })
    elif humidity < 30:
        recommendations.append({
            'type': 'info',
            'title': 'Low Humidity',
            'message': f'Humidity is {humidity}%. Increase irrigation and consider misting for greenhouse crops.',
            'priority': 'low'
        })
    
    return recommendations
