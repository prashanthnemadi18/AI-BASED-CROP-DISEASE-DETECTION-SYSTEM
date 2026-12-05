"""
AgroGuard AI - Flask Backend with Google Gemini Integration
Smart Crop Disease Detection System
"""

import os
import io
import jwt
import json
import logging
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_pymongo import PyMongo
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from bson import ObjectId
import google.generativeai as genai
from PIL import Image
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['MONGO_URI'] = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/agroguard_ai')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize extensions
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Initialize MongoDB with error handling
try:
    mongo = PyMongo(app)
    # Test connection
    mongo.db.command('ping')
    logger.info("✅ MongoDB connected successfully")
except Exception as e:
    logger.warning(f"⚠️ MongoDB connection failed: {e}")
    logger.warning("   The app will run but authentication and history features won't work.")
    logger.warning("   To fix: Install and start MongoDB, or use MongoDB Atlas (cloud)")
    mongo = None

# Configure Google Gemini AI
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    # Try multiple models in order of preference (some might have separate quotas)
    models_to_try = [
        'gemini-flash-lite-latest',  # Try this first - might have separate quota
        'gemini-3.5-flash-lite',      # Recommended replacement
        'gemini-flash-latest',        # Alternative
        'gemini-3.8-flash',           # Another option
    ]
    
    vision_model = None
    chat_model = None
    
    for model_name in models_to_try:
        try:
            test_model = genai.GenerativeModel(model_name)
            # Quick test to see if it works (not hitting quota)
            vision_model = test_model
            chat_model = genai.GenerativeModel(model_name)
            logger.info(f"✅ Google Gemini AI initialized successfully ({model_name})")
            break
        except Exception as e:
            logger.warning(f"⚠️ Could not use {model_name}: {str(e)[:100]}")
            continue
    
    if not vision_model:
        logger.error("❌ All Gemini models failed. You may have hit your daily quota.")
        logger.error("   Please wait 24 hours or upgrade to a paid plan.")
        logger.error("   Free tier: 15 requests/day per model")
else:
    vision_model = None
    chat_model = None
    logger.warning("⚠️ GEMINI_API_KEY not found. Set it in environment variables.")

# Supported crops and diseases
SUPPORTED_CROPS = [
    'Pepper', 'Potato', 'Tomato', 'Rice', 'Wheat', 'Corn', 'Cotton',
    'Sugarcane', 'Soybean', 'Groundnut', 'Onion', 'Garlic', 'Cucumber',
    'Cabbage', 'Cauliflower', 'Brinjal', 'Chili', 'Okra', 'Beans',
    'Peas', 'Carrot', 'Radish', 'Spinach', 'Lettuce', 'Apple', 'Grape',
    'Orange', 'Banana', 'Mango', 'Guava', 'Papaya', 'Strawberry'
]

# Common diseases across crops
DISEASES_INFO = {
    'Pepper': ['Bacterial_Spot', 'Healthy'],
    'Potato': ['Early_Blight', 'Late_Blight', 'Healthy'],
    'Tomato': [
        'Bacterial_Spot', 'Early_Blight', 'Late_Blight', 'Leaf_Mold',
        'Septoria_Leaf_Spot', 'Spider_Mites', 'Target_Spot',
        'Mosaic_Virus', 'Yellow_Leaf_Curl_Virus', 'Healthy'
    ],
    'Rice': ['Blast', 'Brown_Spot', 'Bacterial_Blight', 'Sheath_Blight', 'Healthy'],
    'Wheat': ['Rust', 'Powdery_Mildew', 'Leaf_Blight', 'Smut', 'Healthy'],
    'Corn': ['Leaf_Blight', 'Gray_Leaf_Spot', 'Common_Rust', 'Healthy'],
    'Cotton': ['Bacterial_Blight', 'Leaf_Curl', 'Wilt', 'Healthy'],
    'Sugarcane': ['Red_Rot', 'Smut', 'Rust', 'Healthy'],
    'Soybean': ['Rust', 'Bacterial_Blight', 'Leaf_Spot', 'Healthy'],
    'Groundnut': ['Leaf_Spot', 'Rust', 'Collar_Rot', 'Healthy'],
    'Apple': ['Scab', 'Black_Rot', 'Cedar_Apple_Rust', 'Healthy'],
    'Grape': ['Black_Rot', 'Leaf_Blight', 'Powdery_Mildew', 'Healthy'],
    # Add more as needed - Gemini AI can detect many diseases!
}

# ==================== Helper Functions ====================

def token_required(f):
    """Decorator to protect routes with JWT authentication"""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not mongo:
            return jsonify({'error': 'Database not configured. Authentication disabled.'}), 503
        
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = mongo.db.users.find_one({'_id': ObjectId(data['user_id'])})
            if not current_user:
                return jsonify({'error': 'User not found'}), 401
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
        except Exception as e:
            logger.error(f"Token validation error: {e}")
            return jsonify({'error': 'Token validation failed'}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated


def serialize_doc(doc):
    """Convert MongoDB document to JSON-serializable dict"""
    if doc is None:
        return None
    doc['_id'] = str(doc['_id'])
    if 'password' in doc:
        del doc['password']
    return doc


def analyze_plant_disease(image_bytes):
    """
    Analyze plant disease using Google Gemini Vision API
    Returns structured disease information
    """
    if not vision_model:
        raise Exception("Gemini API not configured. Please set GEMINI_API_KEY environment variable.")
    
    try:
        # Open and validate image
        image = Image.open(io.BytesIO(image_bytes))
        
        # Create detailed prompt for disease detection
        prompt = f"""You are an expert agricultural AI specialized in crop disease detection. Analyze this plant leaf image and provide a detailed assessment.

SUPPORTED CROPS: {', '.join(SUPPORTED_CROPS)} (Pepper Bell, Potato, Tomato)

TASK:
1. Identify if this is a valid plant leaf image
2. Determine if it's one of the supported crops: {', '.join(SUPPORTED_CROPS)}
3. Detect any disease or confirm the plant is healthy
4. Provide confidence level, severity, and recommendations

RESPONSE FORMAT (JSON):
{{
  "is_valid_plant": true/false,
  "crop": "Pepper/Potato/Tomato or null",
  "disease": "Disease_Name or Healthy",
  "confidence": 0.0-1.0,
  "severity": "None/Moderate/High/Very High",
  "description": "Brief disease description",
  "symptoms": ["symptom1", "symptom2", "symptom3"],
  "causes": ["cause1", "cause2"],
  "treatment": ["treatment1", "treatment2", "treatment3"],
  "prevention": ["prevention1", "prevention2", "prevention3"],
  "organic_treatment": ["organic1", "organic2"],
  "chemical_treatment": ["chemical1", "chemical2"]
}}

DISEASE NAMING RULES:
- Use format: "CropName_Disease_Name" (e.g., "Tomato_Early_Blight", "Pepper_Bacterial_Spot")
- For healthy plants: "CropName_Healthy" (e.g., "Tomato_Healthy")
- Use underscores (_) between words

KNOWN DISEASES:
- Pepper: Bacterial_Spot, Healthy
- Potato: Early_Blight, Late_Blight, Healthy  
- Tomato: Bacterial_Spot, Early_Blight, Late_Blight, Leaf_Mold, Septoria_Leaf_Spot, Spider_Mites, Target_Spot, Mosaic_Virus, Yellow_Leaf_Curl_Virus, Healthy

VALIDATION:
- If not a plant leaf → is_valid_plant: false
- If not supported crop → crop: null
- If confidence < 0.6 → indicate uncertainty
- Provide practical, actionable advice for farmers

Analyze the image now and respond ONLY with valid JSON."""

        # Generate content with Gemini (supports both text and images in gemini-pro)
        response = vision_model.generate_content([prompt, image])
        
        # Handle blocked responses
        if not response or not response.text:
            raise Exception("Gemini blocked the request or returned empty response. Try a different image.")
            
        response_text = response.text.strip()
        
        # Extract JSON from response (handle markdown code blocks)
        if '```json' in response_text:
            response_text = response_text.split('```json')[1].split('```')[0].strip()
        elif '```' in response_text:
            response_text = response_text.split('```')[1].split('```')[0].strip()
        
        # Parse JSON response
        result = json.loads(response_text)
        
        logger.info(f"✅ Gemini analysis complete: {result.get('disease', 'Unknown')}")
        return result
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing error: {e}")
        logger.error(f"Response text: {response_text[:500] if 'response_text' in locals() else 'No response'}")
        raise Exception("Failed to parse AI response. Please try again.")
    except Exception as e:
        logger.error(f"Gemini analysis error: {e}")
        raise Exception(f"Disease analysis failed: {str(e)}")


def get_chatbot_response(user_message, context=None):
    """
    Generate chatbot response using Google Gemini
    """
    if not chat_model:
        return {
            'response': "I'm currently offline. Please set up the Gemini API key to chat with me.",
            'suggestions': []
        }
    
    try:
        # Build context-aware prompt
        system_prompt = """You are AgroGuard AI Assistant, a friendly and knowledgeable agricultural expert chatbot. 
Your role is to help farmers with:
- Crop disease information and identification
- Treatment and prevention advice
- Farming tips (watering, fertilization, pest control)
- Using the disease detection system
- General agricultural guidance

RULES:
1. Be friendly, supportive, and use emojis appropriately
2. Provide practical, actionable advice
3. Keep responses concise but informative (2-4 paragraphs max)
4. For complex topics, offer to provide more details
5. Include relevant suggestions for follow-up questions
6. Focus on Pepper, Potato, and Tomato crops primarily
7. If asked about detection, explain to upload image in the "Detect" page

RESPONSE FORMAT:
Provide helpful information in a conversational tone. At the end, suggest 2-4 related questions the user might ask next.
"""
        
        # Add context if available (e.g., recent detection)
        context_text = ""
        if context:
            context_text = f"\n\nCONTEXT: User recently detected {context.get('disease')} in their {context.get('crop')} plant.\n"
        
        full_prompt = f"{system_prompt}{context_text}\n\nUSER: {user_message}\n\nASSISTANT:"
        
        # Generate response
        response = chat_model.generate_content(full_prompt)
        response_text = response.text.strip()
        
        # Extract suggestions (look for questions in response)
        suggestions = []
        lines = response_text.split('\n')
        for line in lines:
            if '?' in line and len(line) < 100:
                # Clean up and add as suggestion
                suggestion = line.strip('- •*123456789. ')
                if suggestion and len(suggestion) > 10:
                    suggestions.append(suggestion)
        
        # Default suggestions if none found
        if not suggestions:
            suggestions = [
                "What diseases can you detect?",
                "How to treat plant diseases?",
                "Prevention tips for healthy crops",
                "Tell me about organic farming"
            ]
        
        return {
            'response': response_text,
            'suggestions': suggestions[:4]  # Limit to 4 suggestions
        }
        
    except Exception as e:
        logger.error(f"Chatbot error: {e}")
        return {
            'response': f"❌ I encountered an error: {str(e)}. Please try asking your question differently.",
            'suggestions': ["What diseases can you detect?", "How to use this system?"]
        }


# ==================== API Routes ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Check backend health and AI model status"""
    try:
        # Check database connection
        if mongo:
            mongo.db.command('ping')
            db_status = 'connected'
        else:
            db_status = 'not configured'
    except Exception as e:
        db_status = f'error: {str(e)}'
    
    return jsonify({
        'status': 'healthy',
        'model_loaded': vision_model is not None,
        'chatbot_loaded': chat_model is not None,
        'database': db_status,
        'supported_crops': SUPPORTED_CROPS,
        'gemini_configured': GEMINI_API_KEY != ''
    })


@app.route('/api/register', methods=['POST'])
def register():
    """Register a new user"""
    if not mongo:
        return jsonify({'error': 'Database not configured. Registration disabled. You can still use disease detection without login.'}), 503
    
    try:
        data = request.json
        name = data.get('name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        # Validation
        if not name or not email or not password:
            return jsonify({'error': 'All fields are required'}), 400
        
        if len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters'}), 400
        
        # Check if user exists
        if mongo.db.users.find_one({'email': email}):
            return jsonify({'error': 'Email already registered'}), 400
        
        # Create user
        user_doc = {
            'name': name,
            'email': email,
            'password': generate_password_hash(password),
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }
        
        result = mongo.db.users.insert_one(user_doc)
        user_id = str(result.inserted_id)
        
        # Generate JWT token
        token = jwt.encode({
            'user_id': user_id,
            'exp': datetime.utcnow() + timedelta(days=30)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        user_doc['_id'] = user_id
        del user_doc['password']
        
        logger.info(f"✅ New user registered: {email}")
        return jsonify({'token': token, 'user': user_doc}), 201
        
    except Exception as e:
        logger.error(f"Registration error: {e}")
        return jsonify({'error': 'Registration failed'}), 500


@app.route('/api/login', methods=['POST'])
def login():
    """Login user"""
    if not mongo:
        return jsonify({'error': 'Database not configured. Login disabled. You can still use disease detection without login.'}), 503
    
    try:
        data = request.json
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400
        
        # Find user
        user = mongo.db.users.find_one({'email': email})
        if not user or not check_password_hash(user['password'], password):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Generate token
        token = jwt.encode({
            'user_id': str(user['_id']),
            'exp': datetime.utcnow() + timedelta(days=30)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        user = serialize_doc(user)
        logger.info(f"✅ User logged in: {email}")
        return jsonify({'token': token, 'user': user})
        
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({'error': 'Login failed'}), 500


@app.route('/api/me', methods=['GET'])
@token_required
def get_me(current_user):
    """Get current user profile"""
    return jsonify({'user': serialize_doc(current_user)})


@app.route('/api/profile', methods=['PATCH'])
@token_required
def update_profile(current_user):
    """Update user profile"""
    try:
        data = request.json
        name = data.get('name', '').strip()
        
        if not name:
            return jsonify({'error': 'Name is required'}), 400
        
        mongo.db.users.update_one(
            {'_id': current_user['_id']},
            {'$set': {'name': name, 'updatedAt': datetime.utcnow()}}
        )
        
        updated_user = mongo.db.users.find_one({'_id': current_user['_id']})
        return jsonify({'user': serialize_doc(updated_user)})
        
    except Exception as e:
        logger.error(f"Profile update error: {e}")
        return jsonify({'error': 'Profile update failed'}), 500


@app.route('/api/predict', methods=['POST'])
def predict_disease():
    """
    Predict plant disease from uploaded image using Google Gemini Vision
    """
    try:
        # Check if image is in request
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided', 'success': False}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'Empty filename', 'success': False}), 400
        
        # Read image bytes
        image_bytes = file.read()
        
        if len(image_bytes) == 0:
            return jsonify({'error': 'Empty file', 'success': False}), 400
        
        # Analyze with Gemini
        result = analyze_plant_disease(image_bytes)
        
        # Validate result
        if not result.get('is_valid_plant', False):
            return jsonify({
                'success': False,
                'status': 'invalid',
                'message': '❌ This doesn\'t appear to be a valid plant leaf image. Please upload a clear photo of a plant leaf.',
                'error': 'Invalid plant image'
            }), 200
        
        if not result.get('crop') or result['crop'] not in SUPPORTED_CROPS:
            return jsonify({
                'success': False,
                'status': 'unsupported',
                'message': f'❌ Unsupported plant detected. This system supports only: {", ".join(SUPPORTED_CROPS)}. Please upload a leaf image from one of these crops.',
                'error': 'Unsupported crop'
            }), 200
        
        confidence = result.get('confidence', 0.0)
        if confidence < 0.6:
            return jsonify({
                'success': False,
                'status': 'uncertain',
                'message': '⚠️ Classification confidence is too low. Please upload a clearer, well-lit image of the plant leaf.',
                'error': 'Low confidence',
                'confidence': confidence
            }), 200
        
        # Format disease name (Crop_Disease format)
        crop = result['crop']
        disease_name = result.get('disease', 'Unknown')
        if not disease_name.startswith(crop):
            disease_name = f"{crop}_{disease_name}"
        
        # Build response
        response_data = {
            'success': True,
            'disease': disease_name,
            'crop': crop,
            'confidence': confidence,
            'severity': result.get('severity', 'Unknown'),
            'description': result.get('description', ''),
            'symptoms': result.get('symptoms', []),
            'causes': result.get('causes', []),
            'treatment': result.get('treatment', []),
            'prevention': result.get('prevention', []),
            'organic_treatment': result.get('organic_treatment', []),
            'chemical_treatment': result.get('chemical_treatment', []),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        logger.info(f"✅ Disease predicted: {disease_name} (confidence: {confidence:.2f})")
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'message': '❌ Failed to analyze the image. Please try again.'
        }), 500


@app.route('/api/detections', methods=['GET'])
@token_required
def get_detections(current_user):
    """Get user's detection history"""
    try:
        detections = list(mongo.db.detections.find(
            {'userId': str(current_user['_id'])}
        ).sort('createdAt', -1).limit(100))
        
        for det in detections:
            det['_id'] = str(det['_id'])
        
        return jsonify({'detections': detections})
        
    except Exception as e:
        logger.error(f"Get detections error: {e}")
        return jsonify({'error': 'Failed to fetch detections'}), 500


@app.route('/api/detections', methods=['POST'])
@token_required
def create_detection(current_user):
    """Save detection to history"""
    try:
        data = request.json
        
        detection_doc = {
            'userId': str(current_user['_id']),
            'disease': data.get('disease', ''),
            'crop': data.get('crop', ''),
            'confidence': data.get('confidence', 0),
            'severity': data.get('severity', 'Unknown'),
            'description': data.get('description', ''),
            'symptoms': data.get('symptoms', []),
            'treatment': data.get('treatment', []),
            'prevention': data.get('prevention', []),
            'imageDataUrl': data.get('imageDataUrl', ''),
            'createdAt': datetime.utcnow(),
            'timestamp': data.get('timestamp', datetime.utcnow().isoformat())
        }
        
        result = mongo.db.detections.insert_one(detection_doc)
        detection_doc['_id'] = str(result.inserted_id)
        
        return jsonify({'detection': detection_doc}), 201
        
    except Exception as e:
        logger.error(f"Create detection error: {e}")
        return jsonify({'error': 'Failed to save detection'}), 500


@app.route('/api/detections', methods=['DELETE'])
@token_required
def clear_detections(current_user):
    """Clear user's detection history"""
    try:
        mongo.db.detections.delete_many({'userId': str(current_user['_id'])})
        return jsonify({'message': 'History cleared successfully'})
    except Exception as e:
        logger.error(f"Clear detections error: {e}")
        return jsonify({'error': 'Failed to clear history'}), 500


@app.route('/api/chatbot/message', methods=['POST'])
def chatbot_message():
    """Handle chatbot messages"""
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Get context if available (e.g., recent detection)
        context = None
        # You can enhance this by passing user context from frontend
        
        # Generate response
        result = get_chatbot_response(user_message, context)
        
        return jsonify({
            'success': True,
            'response': result['response'],
            'suggestions': result['suggestions'],
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Chatbot error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/chatbot/quick-questions', methods=['GET'])
def get_quick_questions():
    """Get quick question suggestions"""
    questions = [
        {'id': 1, 'icon': '🌱', 'question': 'What diseases can you detect?'},
        {'id': 2, 'icon': '💊', 'question': 'How to treat tomato blight?'},
        {'id': 3, 'icon': '💧', 'question': 'When should I water my plants?'},
        {'id': 4, 'icon': '🐛', 'question': 'How to prevent pests naturally?'},
        {'id': 5, 'icon': '🌾', 'question': 'Tips for healthy crop growth'},
        {'id': 6, 'icon': '📸', 'question': 'How does disease detection work?'}
    ]
    return jsonify({'success': True, 'questions': questions})


# ==================== Error Handlers ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({'error': 'File too large (max 16MB)'}), 413


# ==================== Main ====================

if __name__ == '__main__':
    # Verify Gemini API key on startup
    if not GEMINI_API_KEY:
        logger.warning("=" * 60)
        logger.warning("⚠️  WARNING: GEMINI_API_KEY not set!")
        logger.warning("   Set it in your environment:")
        logger.warning("   export GEMINI_API_KEY='your-api-key-here'")
        logger.warning("=" * 60)
    else:
        logger.info("=" * 60)
        logger.info("✅ AgroGuard AI Backend Starting...")
        logger.info(f"   Gemini AI: Configured")
        logger.info(f"   Supported Crops: {', '.join(SUPPORTED_CROPS)}")
        logger.info("=" * 60)
    
    # Run Flask app
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
