# Smart Farming Assistant

## Overview

The Smart Farming Assistant is a comprehensive farm management dashboard built with Streamlit that provides farmers with real-time monitoring, AI-powered analysis, and data-driven decision-making tools. The application integrates IoT sensor data, weather forecasting, AI-based pest detection, and automated irrigation management to optimize crop yields, reduce costs, and promote sustainable farming practices.

The system features six main modules: crop monitoring with environmental sensors, soil analysis with nutrient tracking, weather forecasting with farming recommendations, AI-powered pest detection using computer vision, smart irrigation management with automated scheduling, and comprehensive farm activity record keeping.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit-based web application with multi-page architecture
- **Layout**: Wide layout configuration with responsive column-based design
- **Visualization**: Plotly for interactive charts and real-time data visualization
- **Navigation**: Sidebar-based navigation with dedicated pages for each major feature

### Backend Architecture
- **Data Storage**: SQLite database for sensor readings, crop health records, irrigation events, pest detections, and farm activities
- **AI Services**: Integration with OpenRouter API using OpenAI client for computer vision analysis
- **Weather Integration**: OpenWeatherMap API for current conditions and 7-day forecasts
- **Data Generation**: Synthetic sensor data generation with realistic seasonal and daily patterns

### Core Data Models
- **Sensor Data**: Time-series data for temperature, soil moisture, pH, nitrogen, humidity
- **Crop Health**: Health scores, growth stages, and location-based tracking
- **Irrigation Events**: Duration, water amounts, triggers, and scheduling data
- **Pest Detections**: AI analysis results with confidence scores and treatment recommendations
- **Farm Activities**: Activity logging with types, locations, costs, and notes

### AI Integration Pattern
- **Vision Analysis**: Base64 image encoding for pest detection using Llama 3.2 Vision model
- **Fallback System**: Mock data responses when API keys are unavailable or services fail
- **Structured Responses**: JSON-formatted AI responses for consistent data parsing

### Data Processing Pipeline
- **Real-time Monitoring**: Continuous sensor data ingestion with change detection
- **Trend Analysis**: Historical data analysis for pattern recognition and alerts
- **Recommendation Engine**: AI-driven irrigation scheduling based on sensor data and weather forecasts
- **Alert System**: Threshold-based notifications for critical conditions

## External Dependencies

### AI Services
- **OpenRouter API**: Primary AI service provider for image analysis and crop health assessment
- **OpenAI Client**: SDK for communicating with vision models (Llama 3.2 Vision)

### Weather Services
- **OpenWeatherMap API**: Current weather conditions and 7-day forecasting
- **Geolocation**: Coordinate-based weather data retrieval (default: NYC coordinates)

### Python Libraries
- **Streamlit**: Web application framework and UI components
- **Plotly**: Interactive data visualization and charting
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computations and data generation
- **SQLite3**: Local database operations and data persistence
- **Requests**: HTTP client for external API communications

### Database Schema
- **SQLite**: Local file-based database (smart_farming.db) with tables for sensor data, crop health, irrigation events, pest detections, and farm activities
- **Time-series Design**: Timestamp-based records for historical analysis and trend detection

### Data Sources
- **IoT Sensors**: Simulated sensor network for temperature, moisture, pH, and nutrient monitoring
- **Weather APIs**: External weather data for forecasting and irrigation planning
- **User Inputs**: Manual activity logging and configuration settings
- **AI Analysis**: Computer vision results for pest and disease identification