# API routes for smart features and AI integration

from flask import Blueprint, request, jsonify, current_app, session
from werkzeug.utils import secure_filename
import os
import json
import logging
from datetime import datetime, timedelta
from api.smart_features import PlantDoctorAI, ChatbotAI, WeatherIntegration, SmartIrrigation
from app import db, User, Product, PlantDiagnosis, UserPlant, IoTSensorData

smart_bp = Blueprint('smart', __name__, url_prefix='/api/smart')
logger = logging.getLogger(__name__)

# Initialize AI services
plant_doctor = PlantDoctorAI()
chatbot = ChatbotAI()
weather_service = WeatherIntegration()
irrigation_system = SmartIrrigation()

@smart_bp.route('/diagnose', methods=['POST'])
def diagnose_plant():
    """AI plant diagnosis from image upload"""
    try:
        if 'image' not in request.files:
            return jsonify({'success': False, 'message': 'No image provided'}), 400
        
        image_file = request.files['image']
        if image_file.filename == '':
            return jsonify({'success': False, 'message': 'No image selected'}), 400
        
        # Get optional description
        description = request.form.get('description', '')
        plant_name = request.form.get('plant_name', '')
        
        # Read image data
        image_data = image_file.read()
        
        # Process with AI
        diagnosis_result = plant_doctor.diagnose_plant_image(
            image_data, 
            f"Plant: {plant_name}. Description: {description}"
        )
        
        if diagnosis_result['success']:
            # Save diagnosis to database if user is logged in
            if 'user_id' in session:
                try:
                    diagnosis = PlantDiagnosis(
                        user_id=session['user_id'],
                        plant_name=plant_name or diagnosis_result['diagnosis'].get('plant_identification', 'Unknown'),
                        symptoms=json.dumps(diagnosis_result['diagnosis'].get('symptoms', [])),
                        diagnosis=diagnosis_result['diagnosis'].get('diagnosis', ''),
                        treatment=diagnosis_result['diagnosis'].get('treatment', ''),
                        confidence_score=diagnosis_result['diagnosis'].get('confidence', 0.0),
                        status=diagnosis_result['diagnosis'].get('health_status', 'unknown')
                    )
                    db.session.add(diagnosis)
                    db.session.commit()
                    diagnosis_result['diagnosis']['saved_id'] = diagnosis.id
                except Exception as e:
                    logger.error(f"Failed to save diagnosis: {str(e)}")
        
        return jsonify(diagnosis_result)
        
    except Exception as e:
        logger.error(f"Plant diagnosis error: {str(e)}")
        return jsonify({
            'success': False, 
            'message': 'Diagnosis failed. Please try again.'
        }), 500

@smart_bp.route('/recommendations', methods=['POST'])
def get_plant_recommendations():
    """Get AI-powered plant recommendations"""
    try:
        data = request.get_json()
        
        # Validate required fields
        requirements = {
            'space': data.get('space', 'indoor'),
            'light': data.get('light', 'medium'),
            'care_level': data.get('care_level', 'easy'),
            'pet_friendly': data.get('pet_friendly', False),
            'air_purifying': data.get('air_purifying', False),
            'special_needs': data.get('special_needs', '')
        }
        
        # Get AI recommendations
        result = plant_doctor.get_plant_recommendations(requirements)
        
        if result['success']:
            # Enhance recommendations with database products
            enhanced_recommendations = []
            for rec in result['recommendations']:
                # Find matching products in database
                matching_products = Product.query.filter(
                    Product.name.ilike(f"%{rec['plant_name']}%")
                ).limit(3).all()
                
                rec['available_products'] = [
                    {
                        'id': p.id,
                        'name': p.name,
                        'price': float(p.price),
                        'image_url': p.image_url,
                        'in_stock': p.stock_quantity > 0
                    } for p in matching_products
                ]
                enhanced_recommendations.append(rec)
            
            result['recommendations'] = enhanced_recommendations
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Recommendations error: {str(e)}")
        return jsonify({
            'success': False, 
            'message': 'Failed to get recommendations. Please try again.'
        }), 500

@smart_bp.route('/care-schedule', methods=['POST'])
def generate_care_schedule():
    """Generate personalized care schedule"""
    try:
        data = request.get_json()
        
        plant_name = data.get('plant_name')
        plant_type = data.get('plant_type', 'houseplant')
        environment = data.get('environment', 'indoor')
        
        if not plant_name:
            return jsonify({
                'success': False, 
                'message': 'Plant name is required'
            }), 400
        
        # Generate schedule with AI
        result = plant_doctor.generate_care_schedule(plant_name, plant_type, environment)
        
        if result['success'] and 'user_id' in session:
            # Save as user plant if logged in
            try:
                user_plant = UserPlant(
                    user_id=session['user_id'],
                    plant_name=plant_name,
                    plant_type=plant_type,
                    care_schedule=json.dumps(result['schedule']),
                    next_water_date=datetime.now() + timedelta(days=7),  # Default 7 days
                    location=environment
                )
                db.session.add(user_plant)
                db.session.commit()
                result['plant_id'] = user_plant.id
            except Exception as e:
                logger.error(f"Failed to save user plant: {str(e)}")
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Care schedule error: {str(e)}")
        return jsonify({
            'success': False, 
            'message': 'Failed to generate care schedule. Please try again.'
        }), 500

@smart_bp.route('/chatbot', methods=['POST'])
def chatbot_message():
    """Process chatbot messages"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({
                'success': False, 
                'message': 'Message cannot be empty'
            }), 400
        
        # Get user context
        user_id = session.get('user_id', 'anonymous')
        context = {
            'location': data.get('location'),
            'user_plants': data.get('user_plants', []),
            'current_topic': data.get('current_topic')
        }
        
        # Process message with chatbot AI
        result = chatbot.process_message(user_id, message, context)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Chatbot error: {str(e)}")
        return jsonify({
            'success': False, 
            'response': "I'm having trouble right now. Please try again in a moment.",
            'suggestions': ["Try Again", "Contact Support"]
        }), 500

@smart_bp.route('/weather-recommendations', methods=['POST'])
def get_weather_recommendations():
    """Get weather-based plant care recommendations"""
    try:
        data = request.get_json()
        location = data.get('location')
        
        if not location:
            return jsonify({
                'success': False, 
                'message': 'Location is required'
            }), 400
        
        # Get weather recommendations
        result = weather_service.get_weather_recommendations(location)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Weather recommendations error: {str(e)}")
        return jsonify({
            'success': False, 
            'message': 'Failed to get weather recommendations. Please try again.'
        }), 500

@smart_bp.route('/irrigation-schedule', methods=['GET'])
def get_irrigation_schedule():
    """Get smart irrigation schedule for user's plants"""
    try:
        if 'user_id' not in session:
            return jsonify({
                'success': False, 
                'message': 'Please log in to view irrigation schedule'
            }), 401
        
        user_id = session['user_id']
        
        # Get user's plants
        user_plants = UserPlant.query.filter_by(user_id=user_id).all()
        plant_data = []
        
        for plant in user_plants:
            plant_info = {
                'id': plant.id,
                'name': plant.plant_name,
                'type': plant.plant_type,
                'water_requirement': 'medium',  # Default, could be from plant database
                'size': 'medium',  # Default, could be from user input
                'location': plant.location
            }
            plant_data.append(plant_info)
        
        # Get sensor data (if available)
        sensor_data = {}
        for plant in user_plants:
            sensors = IoTSensorData.query.filter_by(
                device_id=f"plant_{plant.id}"
            ).order_by(IoTSensorData.timestamp.desc()).first()
            
            if sensors:
                sensor_data[plant.id] = {
                    'soil_moisture': {
                        'value': sensors.soil_moisture,
                        'timestamp': sensors.timestamp
                    },
                    'temperature': {
                        'value': sensors.temperature,
                        'timestamp': sensors.timestamp
                    },
                    'humidity': {
                        'value': sensors.humidity,
                        'timestamp': sensors.timestamp
                    }
                }
        
        # Get weather data (you might want to store user's location)
        location = request.args.get('location', 'Mumbai')  # Default location
        weather_result = weather_service.get_weather_recommendations(location)
        weather_data = weather_result.get('weather') if weather_result.get('success') else None
        
        # Calculate irrigation schedule
        schedule = irrigation_system.get_irrigation_schedule(plant_data, sensor_data, weather_data)
        
        return jsonify({
            'success': True,
            'schedule': schedule,
            'last_updated': datetime.now().isoformat(),
            'weather_data': weather_data
        })
        
    except Exception as e:
        logger.error(f"Irrigation schedule error: {str(e)}")
        return jsonify({
            'success': False, 
            'message': 'Failed to get irrigation schedule. Please try again.'
        }), 500

@smart_bp.route('/sensor-data', methods=['POST'])
def receive_sensor_data():
    """Receive IoT sensor data"""
    try:
        data = request.get_json()
        
        # Validate sensor data
        required_fields = ['device_id', 'sensor_type']
        if not all(field in data for field in required_fields):
            return jsonify({
                'success': False, 
                'message': 'Missing required fields'
            }), 400
        
        # Create sensor data record
        sensor_data = IoTSensorData(
            device_id=data['device_id'],
            sensor_type=data['sensor_type'],
            soil_moisture=data.get('soil_moisture'),
            temperature=data.get('temperature'),
            humidity=data.get('humidity'),
            light_level=data.get('light_level'),
            ph_level=data.get('ph_level'),
            nutrient_level=data.get('nutrient_level')
        )
        
        db.session.add(sensor_data)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Sensor data received successfully',
            'data_id': sensor_data.id
        })
        
    except Exception as e:
        logger.error(f"Sensor data error: {str(e)}")
        return jsonify({
            'success': False, 
            'message': 'Failed to record sensor data'
        }), 500

@smart_bp.route('/my-plants', methods=['GET'])
def get_user_plants():
    """Get user's plants with care status"""
    try:
        if 'user_id' not in session:
            return jsonify({
                'success': False, 
                'message': 'Please log in to view your plants'
            }), 401
        
        user_id = session['user_id']
        
        # Get user's plants
        user_plants = UserPlant.query.filter_by(user_id=user_id).all()
        plants_data = []
        
        for plant in user_plants:
            # Get latest sensor data
            latest_sensor = IoTSensorData.query.filter_by(
                device_id=f"plant_{plant.id}"
            ).order_by(IoTSensorData.timestamp.desc()).first()
            
            # Calculate care status
            days_since_water = (datetime.now() - plant.last_watered).days if plant.last_watered else 0
            care_status = 'good'
            
            if days_since_water > 7:
                care_status = 'needs_water'
            elif latest_sensor and latest_sensor.soil_moisture and latest_sensor.soil_moisture < 30:
                care_status = 'needs_water'
            
            plant_data = {
                'id': plant.id,
                'name': plant.plant_name,
                'type': plant.plant_type,
                'location': plant.location,
                'added_date': plant.date_added.isoformat(),
                'last_watered': plant.last_watered.isoformat() if plant.last_watered else None,
                'next_water_date': plant.next_water_date.isoformat() if plant.next_water_date else None,
                'care_status': care_status,
                'care_schedule': json.loads(plant.care_schedule) if plant.care_schedule else None,
                'sensor_data': {
                    'soil_moisture': latest_sensor.soil_moisture if latest_sensor else None,
                    'temperature': latest_sensor.temperature if latest_sensor else None,
                    'humidity': latest_sensor.humidity if latest_sensor else None,
                    'last_reading': latest_sensor.timestamp.isoformat() if latest_sensor else None
                }
            }
            plants_data.append(plant_data)
        
        return jsonify({
            'success': True,
            'plants': plants_data,
            'total_plants': len(plants_data)
        })
        
    except Exception as e:
        logger.error(f"User plants error: {str(e)}")
        return jsonify({
            'success': False, 
            'message': 'Failed to get plants data'
        }), 500

@smart_bp.route('/plant/<int:plant_id>/water', methods=['POST'])
def mark_plant_watered(plant_id):
    """Mark plant as watered"""
    try:
        if 'user_id' not in session:
            return jsonify({
                'success': False, 
                'message': 'Please log in'
            }), 401
        
        user_id = session['user_id']
        
        # Get user's plant
        plant = UserPlant.query.filter_by(
            id=plant_id, 
            user_id=user_id
        ).first()
        
        if not plant:
            return jsonify({
                'success': False, 
                'message': 'Plant not found'
            }), 404
        
        # Update watering info
        plant.last_watered = datetime.now()
        
        # Calculate next watering date (default 7 days, could be from care schedule)
        next_water_days = 7
        if plant.care_schedule:
            try:
                schedule = json.loads(plant.care_schedule)
                watering_freq = schedule.get('watering', {}).get('frequency', 'Every 7 days')
                # Extract number from frequency string
                import re
                numbers = re.findall(r'\d+', watering_freq)
                if numbers:
                    next_water_days = int(numbers[0])
            except:
                pass
        
        plant.next_water_date = datetime.now() + timedelta(days=next_water_days)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Plant watering recorded successfully',
            'next_water_date': plant.next_water_date.isoformat()
        })
        
    except Exception as e:
        logger.error(f"Mark watered error: {str(e)}")
        return jsonify({
            'success': False, 
            'message': 'Failed to record watering'
        }), 500

@smart_bp.route('/diagnosis-history', methods=['GET'])
def get_diagnosis_history():
    """Get user's plant diagnosis history"""
    try:
        if 'user_id' not in session:
            return jsonify({
                'success': False, 
                'message': 'Please log in'
            }), 401
        
        user_id = session['user_id']
        
        # Get diagnosis history
        diagnoses = PlantDiagnosis.query.filter_by(
            user_id=user_id
        ).order_by(PlantDiagnosis.diagnosis_date.desc()).all()
        
        history_data = []
        for diagnosis in diagnoses:
            history_data.append({
                'id': diagnosis.id,
                'plant_name': diagnosis.plant_name,
                'diagnosis_date': diagnosis.diagnosis_date.isoformat(),
                'symptoms': json.loads(diagnosis.symptoms) if diagnosis.symptoms else [],
                'diagnosis': diagnosis.diagnosis,
                'treatment': diagnosis.treatment,
                'status': diagnosis.status,
                'confidence': diagnosis.confidence_score
            })
        
        return jsonify({
            'success': True,
            'history': history_data,
            'total_diagnoses': len(history_data)
        })
        
    except Exception as e:
        logger.error(f"Diagnosis history error: {str(e)}")
        return jsonify({
            'success': False, 
            'message': 'Failed to get diagnosis history'
        }), 500