# Smart Features and AI Integration for Grow Mart
# Plant diagnosis, care recommendations, and chatbot functionality

import json
import requests
from datetime import datetime, timedelta
import io
import base64
import logging

logger = logging.getLogger(__name__)

# Optional imports with fallbacks
try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False
    logger.warning("OpenAI not available - using fallback responses")

try:
    import cv2
    import numpy as np
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False
    logger.warning("OpenCV not available - using basic image processing")

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    logger.warning("PIL not available - image processing will be limited")

try:
    from flask import current_app
    HAS_FLASK = True
except ImportError:
    HAS_FLASK = False
    current_app = None

class PlantDoctorAI:
    """AI-powered plant diagnosis and care recommendations"""
    
    def __init__(self):
        self.openai_key = None
        if HAS_FLASK and current_app:
            self.openai_key = current_app.config.get('OPENAI_API_KEY')
        if self.openai_key and HAS_OPENAI:
            openai.api_key = self.openai_key
    
    def diagnose_plant_image(self, image_data, plant_description=""):
        """
        Diagnose plant issues from image using AI
        """
        try:
            # Prepare the image for analysis
            image = self._process_image(image_data)
            image_base64 = self._image_to_base64(image)
            
            # Create prompt for GPT-4 Vision
            prompt = f"""
            You are an expert plant pathologist. Analyze this plant image and provide:
            
            1. Plant identification (if possible)
            2. Overall health assessment
            3. Any visible problems (diseases, pests, nutrient deficiencies, etc.)
            4. Specific symptoms observed
            5. Likely causes
            6. Treatment recommendations
            7. Prevention tips
            
            Additional context: {plant_description}
            
            Format your response as JSON with the following structure:
            {{
                "plant_identification": "Plant name if identifiable",
                "health_status": "excellent/good/fair/poor/critical",
                "problems_detected": ["list of issues"],
                "symptoms": ["list of visible symptoms"],
                "diagnosis": "Detailed diagnosis",
                "treatment": "Step-by-step treatment plan",
                "prevention": "Prevention recommendations",
                "confidence": 0.95
            }}
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-4-vision-preview",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_base64}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=1000
            )
            
            result = json.loads(response.choices[0].message.content)
            return {
                'success': True,
                'diagnosis': result
            }
            
        except Exception as e:
            logger.error(f"Plant diagnosis error: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'diagnosis': self._fallback_diagnosis()
            }
    
    def get_plant_recommendations(self, user_requirements):
        """
        Get AI-powered plant recommendations based on user requirements
        """
        try:
            prompt = f"""
            Based on the following user requirements, recommend suitable plants:
            
            Requirements:
            - Space: {user_requirements.get('space', 'indoor')}
            - Light conditions: {user_requirements.get('light', 'medium')}
            - Care level: {user_requirements.get('care_level', 'easy')}
            - Pet friendly: {user_requirements.get('pet_friendly', False)}
            - Air purifying: {user_requirements.get('air_purifying', False)}
            - Special needs: {user_requirements.get('special_needs', '')}
            
            Provide 5-8 plant recommendations with reasons why they fit.
            
            Format as JSON:
            {{
                "recommendations": [
                    {{
                        "plant_name": "Common Name",
                        "botanical_name": "Scientific name",
                        "reasons": ["reason1", "reason2"],
                        "care_tips": "Brief care instructions",
                        "match_score": 0.95
                    }}
                ]
            }}
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert plant consultant helping people choose the right plants for their needs."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500
            )
            
            result = json.loads(response.choices[0].message.content)
            return {
                'success': True,
                'recommendations': result.get('recommendations', [])
            }
            
        except Exception as e:
            logger.error(f"Plant recommendations error: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'recommendations': self._fallback_recommendations()
            }
    
    def generate_care_schedule(self, plant_name, plant_type, environment):
        """
        Generate personalized care schedule for a plant
        """
        try:
            prompt = f"""
            Create a detailed care schedule for:
            Plant: {plant_name}
            Type: {plant_type}
            Environment: {environment}
            
            Include:
            1. Watering schedule with frequency and amount
            2. Light requirements and positioning
            3. Fertilizing schedule
            4. Pruning and maintenance
            5. Seasonal care variations
            6. Common problems to watch for
            
            Format as JSON:
            {{
                "watering": {{
                    "frequency": "Every X days",
                    "amount": "Amount description",
                    "time": "Best time of day",
                    "seasonal_variations": "How to adjust by season"
                }},
                "light": {{
                    "requirement": "Light level needed",
                    "duration": "Hours per day",
                    "positioning": "Where to place",
                    "notes": "Additional light tips"
                }},
                "fertilizer": {{
                    "frequency": "How often",
                    "type": "Type of fertilizer",
                    "season": "When to fertilize",
                    "amount": "How much"
                }},
                "pruning": {{
                    "frequency": "How often to prune",
                    "timing": "Best time to prune",
                    "method": "How to prune safely"
                }},
                "monitoring": ["List of things to watch for"]
            }}
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert horticulturist providing detailed plant care guidance."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1200
            )
            
            result = json.loads(response.choices[0].message.content)
            return {
                'success': True,
                'schedule': result
            }
            
        except Exception as e:
            logger.error(f"Care schedule generation error: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'schedule': self._fallback_care_schedule()
            }
    
    def _process_image(self, image_data):
        """Process and optimize image for analysis"""
        image = Image.open(io.BytesIO(image_data))
        
        # Resize if too large
        max_size = 1024
        if max(image.size) > max_size:
            image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        return image
    
    def _image_to_base64(self, image):
        """Convert PIL image to base64 string"""
        buffer = io.BytesIO()
        image.save(buffer, format='JPEG', quality=85)
        return base64.b64encode(buffer.getvalue()).decode()
    
    def _fallback_diagnosis(self):
        """Fallback diagnosis when AI is not available"""
        return {
            "plant_identification": "Unable to identify",
            "health_status": "needs_assessment",
            "problems_detected": ["Requires manual inspection"],
            "symptoms": ["Please describe symptoms"],
            "diagnosis": "AI diagnosis temporarily unavailable. Please contact our plant experts for manual assessment.",
            "treatment": "Schedule a consultation with our plant doctors for proper diagnosis.",
            "prevention": "Regular monitoring and proper care are essential for plant health.",
            "confidence": 0.0
        }
    
    def _fallback_recommendations(self):
        """Fallback recommendations when AI is not available"""
        return [
            {
                "plant_name": "Snake Plant",
                "botanical_name": "Sansevieria trifasciata",
                "reasons": ["Low maintenance", "Low light tolerant", "Air purifying"],
                "care_tips": "Water sparingly, tolerates neglect well",
                "match_score": 0.9
            },
            {
                "plant_name": "Peace Lily",
                "botanical_name": "Spathiphyllum",
                "reasons": ["Beautiful flowers", "Air purifying", "Medium care"],
                "care_tips": "Keep soil moist, bright indirect light",
                "match_score": 0.85
            }
        ]
    
    def _fallback_care_schedule(self):
        """Fallback care schedule when AI is not available"""
        return {
            "watering": {
                "frequency": "Check soil weekly",
                "amount": "Water thoroughly when dry",
                "time": "Morning is best",
                "seasonal_variations": "Less in winter"
            },
            "light": {
                "requirement": "Bright indirect light",
                "duration": "6-8 hours",
                "positioning": "Near window, not direct sun",
                "notes": "Rotate weekly for even growth"
            },
            "fertilizer": {
                "frequency": "Monthly in growing season",
                "type": "Balanced liquid fertilizer",
                "season": "Spring through fall",
                "amount": "Half strength"
            },
            "pruning": {
                "frequency": "As needed",
                "timing": "Spring is best",
                "method": "Remove dead or yellowing leaves"
            },
            "monitoring": ["Leaf color changes", "Pest presence", "Soil moisture"]
        }

class ChatbotAI:
    """AI-powered chatbot for plant care assistance"""
    
    def __init__(self):
        self.plant_doctor = PlantDoctorAI()
        self.conversation_context = {}
    
    def process_message(self, user_id, message, context=None):
        """Process user message and generate response"""
        try:
            # Get or create conversation context
            if user_id not in self.conversation_context:
                self.conversation_context[user_id] = {
                    'history': [],
                    'current_topic': None,
                    'user_plants': [],
                    'location': None
                }
            
            user_context = self.conversation_context[user_id]
            if context:
                user_context.update(context)
            
            # Add user message to history
            user_context['history'].append({
                'role': 'user',
                'content': message,
                'timestamp': datetime.now()
            })
            
            # Determine intent and generate response
            response_data = self._generate_response(message, user_context)
            
            # Add bot response to history
            user_context['history'].append({
                'role': 'assistant',
                'content': response_data['response'],
                'timestamp': datetime.now()
            })
            
            # Keep only last 10 messages
            if len(user_context['history']) > 10:
                user_context['history'] = user_context['history'][-10:]
            
            return {
                'success': True,
                'response': response_data['response'],
                'suggestions': response_data.get('suggestions', []),
                'action': response_data.get('action'),
                'context': user_context
            }
            
        except Exception as e:
            logger.error(f"Chatbot processing error: {str(e)}")
            return {
                'success': False,
                'response': "I'm having trouble processing your request right now. Please try again or contact our support team.",
                'suggestions': ["Contact Support", "Try Again", "Main Menu"]
            }
    
    def _generate_response(self, message, context):
        """Generate contextual response using AI"""
        try:
            # Build conversation history for context
            recent_history = context['history'][-5:]  # Last 5 messages
            history_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in recent_history])
            
            system_prompt = """
            You are a helpful plant care assistant for Grow Mart nursery. You help customers with:
            - Plant identification and selection
            - Plant care instructions
            - Problem diagnosis
            - Product recommendations
            - Service bookings
            
            Be friendly, knowledgeable, and helpful. If you need more information, ask specific questions.
            Always provide actionable advice and suggest relevant products or services when appropriate.
            
            If the user wants to:
            - Upload image for diagnosis: suggest image upload
            - Schedule consultation: offer booking form
            - Buy products: recommend from our catalog
            - Get care schedule: offer to create personalized schedule
            """
            
            user_prompt = f"""
            Recent conversation:
            {history_text}
            
            Current message: {message}
            
            User context:
            - Location: {context.get('location', 'Not specified')}
            - Previous plants mentioned: {', '.join(context.get('user_plants', []))}
            - Current topic: {context.get('current_topic', 'General')}
            
            Provide a helpful response with suggested follow-up actions.
            Format as JSON:
            {{
                "response": "Your helpful response",
                "suggestions": ["Quick reply 1", "Quick reply 2", "Quick reply 3"],
                "action": {{"type": "action_type", "data": "action_data"}},
                "topic": "current_topic"
            }}
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=800
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Update context topic
            if result.get('topic'):
                context['current_topic'] = result['topic']
            
            return result
            
        except Exception as e:
            logger.error(f"Response generation error: {str(e)}")
            return self._fallback_response(message)
    
    def _fallback_response(self, message):
        """Fallback response when AI is not available"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ['water', 'watering']):
            return {
                "response": "Watering is crucial for plant health! Most plants prefer deep, infrequent watering. Check the soil moisture by inserting your finger 1-2 inches deep. Water when the top inch feels dry.",
                "suggestions": ["Watering Schedule", "Plant Type?", "More Tips"],
                "topic": "watering"
            }
        elif any(word in message_lower for word in ['light', 'lighting', 'sun']):
            return {
                "response": "Light requirements vary by plant type. Most houseplants prefer bright, indirect light. Direct sunlight can burn leaves, while too little light causes stretching and poor growth.",
                "suggestions": ["Light Requirements", "Plant Recommendations", "Indoor Setup"],
                "topic": "lighting"
            }
        elif any(word in message_lower for word in ['pest', 'bug', 'insects']):
            return {
                "response": "Pest problems are common but manageable! Can you describe what you're seeing? Common signs include tiny holes in leaves, sticky honeydew, or visible insects.",
                "suggestions": ["Upload Photo", "Describe Problem", "Treatment Options"],
                "action": {"type": "show_image_upload"},
                "topic": "pest_control"
            }
        else:
            return {
                "response": "I'm here to help with all your plant care questions! What would you like to know about?",
                "suggestions": ["Plant Care Tips", "Plant Problems", "Product Recommendations", "Schedule Consultation"],
                "topic": "general"
            }

class WeatherIntegration:
    """Weather-based plant care recommendations"""
    
    def __init__(self):
        self.api_key = None
        self.base_url = "https://api.openweathermap.org/data/2.5"
    
    def _get_api_key(self):
        """Lazy loading of API key"""
        if not self.api_key and HAS_FLASK and current_app:
            self.api_key = current_app.config.get('WEATHER_API_KEY')
        return self.api_key
    
    def get_weather_recommendations(self, location):
        """Get weather-based plant care recommendations"""
        try:
            # Get current weather
            weather_data = self._get_weather(location)
            if not weather_data:
                return {'success': False, 'message': 'Weather data unavailable'}
            
            # Get forecast
            forecast_data = self._get_forecast(location)
            
            # Generate recommendations
            recommendations = self._generate_weather_recommendations(weather_data, forecast_data)
            
            return {
                'success': True,
                'weather': weather_data,
                'forecast': forecast_data,
                'recommendations': recommendations
            }
            
        except Exception as e:
            logger.error(f"Weather integration error: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def _get_weather(self, location):
        """Get current weather data"""
        api_key = self._get_api_key()
        if not api_key:
            return None
            
        try:
            url = f"{self.base_url}/weather"
            params = {
                'q': location,
                'appid': api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            return response.json()
            
        except requests.RequestException as e:
            logger.error(f"Weather API error: {str(e)}")
            return None
    
    def _get_forecast(self, location):
        """Get weather forecast"""
        api_key = self._get_api_key()
        if not api_key:
            return None
            
        try:
            url = f"{self.base_url}/forecast"
            params = {
                'q': location,
                'appid': api_key,
                'units': 'metric',
                'cnt': 8  # 24 hours (3-hour intervals)
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            return response.json()
            
        except requests.RequestException as e:
            logger.error(f"Forecast API error: {str(e)}")
            return None
    
    def _generate_weather_recommendations(self, weather, forecast):
        """Generate plant care recommendations based on weather"""
        recommendations = []
        
        if weather:
            temp = weather['main']['temp']
            humidity = weather['main']['humidity']
            weather_desc = weather['weather'][0]['description']
            
            # Temperature-based recommendations
            if temp > 35:
                recommendations.append({
                    'type': 'warning',
                    'title': 'Extreme Heat Warning',
                    'message': 'Move potted plants to shade and increase watering frequency. Provide extra humidity.',
                    'urgency': 'high'
                })
            elif temp < 5:
                recommendations.append({
                    'type': 'warning',
                    'title': 'Cold Weather Alert',
                    'message': 'Protect sensitive plants from frost. Reduce watering and bring containers indoors.',
                    'urgency': 'high'
                })
            
            # Humidity recommendations
            if humidity < 30:
                recommendations.append({
                    'type': 'tip',
                    'title': 'Low Humidity',
                    'message': 'Increase humidity around plants with water trays or humidifiers.',
                    'urgency': 'medium'
                })
            elif humidity > 80:
                recommendations.append({
                    'type': 'tip',
                    'title': 'High Humidity',
                    'message': 'Ensure good air circulation to prevent fungal issues.',
                    'urgency': 'medium'
                })
            
            # Weather-specific recommendations
            if 'rain' in weather_desc:
                recommendations.append({
                    'type': 'tip',
                    'title': 'Rainy Weather',
                    'message': 'Skip watering outdoor plants and ensure good drainage to prevent root rot.',
                    'urgency': 'low'
                })
            elif 'clear' in weather_desc or 'sun' in weather_desc:
                recommendations.append({
                    'type': 'tip',
                    'title': 'Sunny Weather',
                    'message': 'Great day for outdoor plants! Check soil moisture and provide shade if needed.',
                    'urgency': 'low'
                })
        
        return recommendations

# Smart irrigation system
class SmartIrrigation:
    """IoT-based smart irrigation recommendations"""
    
    def __init__(self):
        pass
    
    def get_irrigation_schedule(self, plant_data, sensor_data, weather_data):
        """Calculate optimal irrigation schedule"""
        schedule = []
        
        for plant in plant_data:
            plant_schedule = self._calculate_plant_schedule(
                plant, sensor_data.get(plant['id'], {}), weather_data
            )
            schedule.append(plant_schedule)
        
        return schedule
    
    def _calculate_plant_schedule(self, plant, sensors, weather):
        """Calculate irrigation schedule for individual plant"""
        base_frequency = self._get_base_frequency(plant['water_requirement'])
        
        # Adjust based on weather
        weather_factor = 1.0
        if weather:
            if weather.get('rain', 0) > 5:  # mm of rain
                weather_factor = 0.5  # Reduce watering
            elif weather.get('temperature', 20) > 30:
                weather_factor = 1.5  # Increase watering
        
        # Adjust based on soil moisture sensor
        moisture_factor = 1.0
        if sensors.get('soil_moisture'):
            moisture_level = sensors['soil_moisture']['value']
            if moisture_level > 70:  # Soil is wet
                moisture_factor = 0.3
            elif moisture_level < 30:  # Soil is dry
                moisture_factor = 2.0
        
        # Calculate final schedule
        adjusted_frequency = base_frequency * weather_factor * moisture_factor
        
        return {
            'plant_id': plant['id'],
            'plant_name': plant['name'],
            'next_watering': datetime.now() + timedelta(days=adjusted_frequency),
            'frequency_days': round(adjusted_frequency, 1),
            'amount_ml': self._calculate_water_amount(plant),
            'factors': {
                'base': base_frequency,
                'weather': weather_factor,
                'moisture': moisture_factor
            }
        }
    
    def _get_base_frequency(self, water_requirement):
        """Get base watering frequency in days"""
        frequencies = {
            'low': 7,
            'medium': 3,
            'high': 1
        }
        return frequencies.get(water_requirement, 3)
    
    def _calculate_water_amount(self, plant):
        """Calculate water amount based on plant size and type"""
        base_amounts = {
            'small': 100,
            'medium': 250,
            'large': 500
        }
        
        plant_size = plant.get('size', 'medium')
        return base_amounts.get(plant_size, 250)