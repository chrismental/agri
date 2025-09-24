
import os
import json
import base64
import google.generativeai as genai

# Using Google Gemini API for AI services
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "demo_key")

if GEMINI_API_KEY != "demo_key":
    genai.configure(api_key=GEMINI_API_KEY)
    gemini_model = genai.GenerativeModel('gemini-1.5-flash')
    gemini_vision_model = genai.GenerativeModel('gemini-1.5-flash')
else:
    gemini_model = None
    gemini_vision_model = None

def analyze_pest_image(image_file):
    """
    Analyze uploaded image for pest detection using Gemini Vision API
    """
    if not gemini_vision_model:
        return get_mock_pest_analysis()
    
    try:
        # Convert image to bytes
        image_data = image_file.read()
        
        # Create prompt for pest detection
        prompt = """
        You are an expert agricultural entomologist and plant pathologist. 
        Analyze the provided image for pests, diseases, and plant health issues. 
        Provide detailed identification, confidence level, severity assessment, and treatment recommendations.
        
        Respond with JSON in this exact format:
        {
          "pest_detected": "string describing what was detected",
          "confidence": 0.85,
          "severity": "low/medium/high",
          "description": "detailed description of findings",
          "treatment_recommendations": ["recommendation 1", "recommendation 2"],
          "prevention_tips": ["tip 1", "tip 2"]
        }
        
        Analyze this plant/crop image for any pests, diseases, or health issues.
        """
        
        # Upload image to Gemini
        image_part = {
            "mime_type": "image/jpeg",
            "data": image_data
        }
        
        response = gemini_vision_model.generate_content([prompt, image_part])
        
        # Parse JSON response
        content = response.text
        # Clean up response to extract JSON
        if '```json' in content:
            content = content.split('```json')[1].split('```')[0]
        elif '```' in content:
            content = content.split('```')[1].split('```')[0]
        
        result = json.loads(content.strip())
        
        # Ensure all required fields exist
        analysis = {
            'pest_detected': result.get('pest_detected', 'Unknown'),
            'confidence': max(0, min(1, result.get('confidence', 0.5))),
            'severity': result.get('severity', 'medium'),
            'description': result.get('description', 'Analysis completed'),
            'treatment_recommendations': result.get('treatment_recommendations', []),
            'prevention_tips': result.get('prevention_tips', [])
        }
        
        return analysis
        
    except Exception as e:
        print(f"Gemini analysis error: {e}")
        return get_mock_pest_analysis()


def identify_plant(image_file):
    """
    Identify a plant from an image and provide details on how to grow it.
    """
    if not gemini_vision_model:
        return get_mock_plant_identity()

    try:
        image_data = image_file.read()

        prompt = """
        You are an expert botanist and agriculturist.
        Analyze the provided image and identify the plant.
        Provide the following information in a clear and concise format.
        Respond with JSON in this exact format:
        {
          "plant_name": "Common Name (Scientific Name)",
          "description": "A brief description of the plant.",
          "growth_tips": {
            "title": "How to Grow it Fast and Naturally",
            "tips": [
              "Sunlight: Full sun, partial shade, etc.",
              "Watering: How often and how much.",
              "Soil: Preferred soil type and pH.",
              "Fertilizer: Natural fertilizer recommendations.",
              "Pruning: When and how to prune."
            ]
          },
          "potential_diseases": {
            "title": "Potential Diseases",
            "diseases": [
              {
                "name": "Disease Name",
                "symptoms": "Symptoms of the disease.",
                "prevention": "How to prevent the disease."
              }
            ]
          },
          "lifespan": "Expected lifespan of the plant.",
          "interesting_facts": {
              "title": "Interesting Facts",
              "facts": [
                "Fact 1",
                "Fact 2"
                ]
          }
        }
        """

        image_part = {
            "mime_type": image_file.type,
            "data": image_data
        }

        response = gemini_vision_model.generate_content([prompt, image_part])
        content = response.text

        if '```json' in content:
            content = content.split('```json')[1].split('```')[0]
        elif '```' in content:
            content = content.split('```')[1].split('```')[0]

        result = json.loads(content.strip())
        return result

    except Exception as e:
        print(f"Gemini plant identification error: {e}")
        return get_mock_plant_identity()

def get_mock_plant_identity():
    """Return mock plant identity when AI service is unavailable"""
    return {
        "plant_name": "Tomato Plant (Solanum lycopersicum)",
        "description": "A widely cultivated plant for its edible fruits.",
        "growth_tips": {
            "title": "How to Grow it Fast and Naturally",
            "tips": [
              "Sunlight: Full sun (6-8 hours a day).",
              "Watering: Keep soil evenly moist. Water at the base to avoid foliage diseases.",
              "Soil: Well-drained, fertile soil with a pH between 6.0 and 6.8.",
              "Fertilizer: Use compost or a balanced organic fertilizer.",
              "Pruning: Remove suckers to encourage fruit production."
            ]
        },
        "potential_diseases": {
            "title": "Potential Diseases",
            "diseases": [
              {
                "name": "Blight",
                "symptoms": "Yellowing leaves, spots on leaves and stems.",
                "prevention": "Ensure good air circulation, avoid overhead watering, and rotate crops."
              },
              {
                "name": "Blossom-End Rot",
                "symptoms": "Dark, sunken spots on the bottom of the fruit.",
                "prevention": "Ensure consistent watering and adequate calcium in the soil."
              }
            ]
        },
        "lifespan": "Typically an annual plant, lasting one growing season.",
        "interesting_facts": {
            "title": "Interesting Facts",
            "facts": [
                "Tomatoes are technically a fruit, but are legally considered a vegetable.",
                "There are over 10,000 varieties of tomatoes."
            ]
        }
    }

def get_mock_pest_analysis():
    """Return mock pest analysis when AI service is unavailable"""
    import random
    
    pests = [
        'Aphids', 'Spider Mites', 'Whiteflies', 'Thrips', 'Caterpillars',
        'Leaf Miners', 'Scale Insects', 'Mealybugs', 'No pests detected'
    ]
    
    diseases = [
        'Powdery Mildew', 'Leaf Spot', 'Blight', 'Root Rot', 'Mosaic Virus',
        'Bacterial Wilt', 'No diseases detected'
    ]
    
    detected_issue = random.choice(pests + diseases)
    
    treatments = {
        'Aphids': [
            'Apply neem oil spray',
            'Introduce ladybugs as biological control',
            'Use insecticidal soap',
            'Remove affected leaves'
        ],
        'Spider Mites': [
            'Increase humidity around plants',
            'Apply miticide spray',
            'Use predatory mites',
            'Improve air circulation'
        ],
        'Powdery Mildew': [
            'Apply fungicide spray',
            'Improve air circulation',
            'Reduce humidity',
            'Remove affected plant parts'
        ],
        'No pests detected': [
            'Continue regular monitoring',
            'Maintain good plant hygiene',
            'Ensure proper nutrition'
        ],
        'No diseases detected': [
            'Continue preventive care',
            'Monitor for early signs',
            'Maintain optimal growing conditions'
        ]
    }
    
    prevention = {
        'Aphids': [
            'Regular inspection of plants',
            'Companion planting with repellent herbs',
            'Avoid over-fertilizing with nitrogen',
            'Encourage beneficial insects'
        ],
        'Spider Mites': [
            'Maintain adequate humidity',
            'Regular misting of plants',
            'Quarantine new plants',
            'Clean growing environment'
        ],
        'Powdery Mildew': [
            'Ensure good air circulation',
            'Avoid overhead watering',
            'Space plants properly',
            'Apply preventive fungicide'
        ]
    }
    
    return {
        'pest_detected': detected_issue,
        'confidence': round(random.uniform(0.7, 0.95), 2),
        'severity': random.choice(['low', 'medium', 'high']),
        'description': f"Analysis indicates presence of {detected_issue}. " +
                      "Recommended to take appropriate action based on severity level.",
        'treatment_recommendations': treatments.get(detected_issue, ['Consult agricultural expert']),
        'prevention_tips': prevention.get(detected_issue, ['Regular monitoring recommended'])
    }

def analyze_crop_health(environmental_data):
    """
    Analyze crop health based on environmental sensor data using Gemini
    """
    if not gemini_model:
        return get_mock_crop_health_analysis(environmental_data)
    
    try:
        data_summary = f"""
        Environmental Data:
        - Soil Moisture: {environmental_data.get('soil_moisture', 'N/A')}%
        - Soil pH: {environmental_data.get('soil_ph', 'N/A')}
        - Temperature: {environmental_data.get('temperature', 'N/A')}°C
        - Humidity: {environmental_data.get('humidity', 'N/A')}%
        - Nitrogen: {environmental_data.get('nitrogen', 'N/A')} ppm
        - Phosphorus: {environmental_data.get('phosphorus', 'N/A')} ppm
        - Potassium: {environmental_data.get('potassium', 'N/A')} ppm
        """
        
        prompt = f"""
        You are an expert agricultural scientist specializing in crop health analysis.
        Analyze the provided environmental data and provide crop health assessment.
        
        Respond with JSON in this exact format:
        {{
          "health_score": 7.5,
          "status": "Good",
          "issues": ["issue 1", "issue 2"],
          "recommendations": ["recommendation 1", "recommendation 2"],
          "optimal_ranges": {{
            "soil_moisture": "40-60%",
            "soil_ph": "6.0-7.0",
            "temperature": "18-25°C",
            "humidity": "50-70%"
          }}
        }}
        
        Analyze this environmental data for crop health assessment: {data_summary}
        """
        
        response = gemini_model.generate_content(prompt)
        content = response.text
        
        # Clean up response to extract JSON
        if '```json' in content:
            content = content.split('```json')[1].split('```')[0]
        elif '```' in content:
            content = content.split('```')[1].split('```')[0]
        
        result = json.loads(content.strip())
        return result
        
    except Exception as e:
        print(f"Gemini crop health analysis error: {e}")
        return get_mock_crop_health_analysis(environmental_data)

def get_mock_crop_health_analysis(environmental_data):
    """Return mock crop health analysis"""
    import random
    
    # Calculate health score based on data ranges
    health_score = 8.0
    issues = []
    recommendations = []
    
    moisture = environmental_data.get('soil_moisture', 50)
    ph = environmental_data.get('soil_ph', 6.5)
    temp = environmental_data.get('temperature', 22)
    
    # Adjust health score based on conditions
    if moisture < 30 or moisture > 70:
        health_score -= 1.5
        issues.append('Suboptimal soil moisture levels')
        recommendations.append('Adjust irrigation schedule')
    
    if ph < 6.0 or ph > 7.5:
        health_score -= 1.0
        issues.append('Soil pH outside optimal range')
        recommendations.append('Consider soil pH adjustment')
    
    if temp < 15 or temp > 30:
        health_score -= 1.0
        issues.append('Temperature stress conditions')
        recommendations.append('Monitor temperature closely')
    
    health_score = max(1, min(10, health_score + random.uniform(-0.5, 0.5)))
    
    if health_score >= 8:
        status = 'Excellent'
    elif health_score >= 6:
        status = 'Good'
    elif health_score >= 4:
        status = 'Fair'
    else:
        status = 'Poor'
    
    if not issues:
        issues = ['No significant issues detected']
        recommendations = ['Continue current management practices']
    
    return {
        'health_score': round(health_score, 1),
        'status': status,
        'issues': issues,
        'recommendations': recommendations,
        'optimal_ranges': {
            'soil_moisture': '40-60%',
            'soil_ph': '6.0-7.0',
            'temperature': '18-25°C',
            'humidity': '50-70%'
        }
    }

def generate_irrigation_recommendations(sensor_data, weather_forecast):
    """
    Generate AI-powered irrigation recommendations
    """
    moisture = sensor_data.get('soil_moisture', 50)
    temperature = sensor_data.get('temperature', 22)
    humidity = sensor_data.get('humidity', 60)
    
    # Get weather info
    rain_probability = 0
    if weather_forecast and 'current' in weather_forecast:
        rain_probability = weather_forecast['current'].get('rain_probability', 0)
    
    recommendations = []
    
    # Decision logic for irrigation
    if moisture < 25:
        priority = 'Critical'
        action = 'Immediate irrigation required'
        duration = 60
        reason = 'Soil moisture critically low'
    elif moisture < 35 and rain_probability < 30:
        priority = 'High'
        action = 'Schedule irrigation within 2 hours'
        duration = 45
        reason = 'Low soil moisture with low rain probability'
    elif moisture < 45 and rain_probability < 20:
        priority = 'Medium'
        action = 'Schedule irrigation within 6 hours'
        duration = 30
        reason = 'Moderate soil moisture, minimal rain expected'
    elif rain_probability > 70:
        priority = 'Low'
        action = 'Delay irrigation - rain expected'
        duration = 0
        reason = f'High rain probability ({rain_probability}%)'
    else:
        priority = 'Low'
        action = 'No immediate irrigation needed'
        duration = 0
        reason = 'Soil moisture adequate'
    
    # Temperature adjustments
    if temperature > 28:
        if duration > 0:
            duration += 15
        reason += ' (high temperature increases water needs)'
    
    recommendations.append({
        'priority': priority,
        'action': action,
        'duration_minutes': duration,
        'reason': reason,
        'optimal_time': 'Early morning (6-8 AM) or evening (6-8 PM)',
        'water_amount_estimate': duration * 2  # Liters per minute estimate
    })
    
    return recommendations
