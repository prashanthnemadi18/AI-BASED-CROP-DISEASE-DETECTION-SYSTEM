# 🌾 AgroGuard AI - Backend Server

Flask backend with **Google Gemini AI** integration for smart crop disease detection.

## 🚀 Features

- ✅ **Google Gemini Vision API** for plant disease detection
- ✅ **Google Gemini Pro** for intelligent chatbot
- ✅ **JWT Authentication** with secure user management
- ✅ **MongoDB** for data persistence
- ✅ **REST API** endpoints for frontend integration
- ✅ Supports **Pepper, Potato, and Tomato** crops
- ✅ Detection history and analytics
- ✅ Production-ready error handling

## 📋 Prerequisites

Before running the backend, make sure you have:

1. **Python 3.8+** installed
2. **MongoDB** running (locally or MongoDB Atlas)
3. **Google Gemini API Key** (free tier available)

## 🔑 Get Your Google Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Get API Key"** or **"Create API Key"**
4. Copy your API key (looks like: `AIzaSy...`)
5. Keep it secret! Never commit it to GitHub

**Free Tier Limits:**
- 60 requests per minute
- Perfect for development and testing

## 📦 Installation

### Step 1: Clone and Navigate

```bash
cd backend
```

### Step 2: Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the `backend` folder:

```bash
copy .env.example .env
```

Edit `.env` and add your API key:

```env
GEMINI_API_KEY=AIzaSy...your-actual-api-key-here
MONGO_URI=mongodb://localhost:27017/agroguard_ai
SECRET_KEY=your-random-secret-key-for-jwt
PORT=5000
```

### Step 5: Start MongoDB

**Option A: Local MongoDB**
```bash
# Windows: Start MongoDB service
net start MongoDB

# macOS: 
brew services start mongodb-community

# Linux:
sudo systemctl start mongod
```

**Option B: MongoDB Atlas (Cloud - Free Tier)**
1. Create account at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Create a free cluster
3. Get connection string and update `MONGO_URI` in `.env`

### Step 6: Run the Server

```bash
python app.py
```

You should see:
```
✅ Google Gemini AI initialized successfully
✅ AgroGuard AI Backend Starting...
   Gemini AI: Configured
   Supported Crops: Pepper, Potato, Tomato
 * Running on http://0.0.0.0:5000
```

## 🧪 Test the API

### Check Health
```bash
curl http://localhost:5000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "chatbot_loaded": true,
  "database": "connected",
  "supported_crops": ["Pepper", "Potato", "Tomato"],
  "gemini_configured": true
}
```

### Test Disease Detection
```bash
curl -X POST http://localhost:5000/api/predict \
  -F "image=@path/to/plant_image.jpg"
```

## 📡 API Endpoints

### Authentication

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/api/register` | POST | Register new user | No |
| `/api/login` | POST | Login user | No |
| `/api/me` | GET | Get current user | Yes |
| `/api/profile` | PATCH | Update profile | Yes |

### Disease Detection

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/api/predict` | POST | Analyze plant image | No |
| `/api/detections` | GET | Get detection history | Yes |
| `/api/detections` | POST | Save detection | Yes |
| `/api/detections` | DELETE | Clear history | Yes |

### Chatbot

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/api/chatbot/message` | POST | Chat with AI | No |
| `/api/chatbot/quick-questions` | GET | Get quick questions | No |

### System

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/api/health` | GET | Check server status | No |

## 📝 API Usage Examples

### 1. Register User
```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Farmer",
    "email": "john@example.com",
    "password": "password123"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "password123"
  }'
```

### 3. Predict Disease (with token)
```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "image=@tomato_leaf.jpg"
```

### 4. Chat with AI
```bash
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "How do I treat tomato blight?"
  }'
```

## 🎯 Supported Crops & Diseases

### 🌶️ Pepper (Bell)
- Bacterial Spot
- Healthy

### 🥔 Potato
- Early Blight
- Late Blight
- Healthy

### 🍅 Tomato
- Bacterial Spot
- Early Blight
- Late Blight
- Leaf Mold
- Septoria Leaf Spot
- Spider Mites
- Target Spot
- Mosaic Virus
- Yellow Leaf Curl Virus
- Healthy

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | Required |
| `MONGO_URI` | MongoDB connection string | `mongodb://localhost:27017/agroguard_ai` |
| `SECRET_KEY` | JWT secret key | Change in production |
| `PORT` | Server port | 5000 |

## 🐛 Troubleshooting

### 1. "GEMINI_API_KEY not found"
- Make sure `.env` file exists in `backend` folder
- Check API key is set: `GEMINI_API_KEY=AIzaSy...`
- API key should NOT have quotes

### 2. "Database connection error"
- Ensure MongoDB is running
- Check `MONGO_URI` in `.env`
- For local: `mongodb://localhost:27017/agroguard_ai`
- For Atlas: Use connection string from MongoDB Atlas

### 3. "Module not found"
- Activate virtual environment: `venv\Scripts\activate` (Windows)
- Reinstall: `pip install -r requirements.txt`

### 4. "Port 5000 already in use"
- Change port in `.env`: `PORT=5001`
- Or kill process using port 5000

### 5. "Invalid API key"
- Verify API key at [Google AI Studio](https://makersuite.google.com/app/apikey)
- Make sure Gemini API is enabled
- Check for extra spaces in `.env`

## 📊 Response Format

### Successful Disease Detection
```json
{
  "success": true,
  "disease": "Tomato_Early_Blight",
  "crop": "Tomato",
  "confidence": 0.92,
  "severity": "High",
  "description": "Early blight description...",
  "symptoms": ["Dark spots on leaves", "..."],
  "causes": ["Fungal infection", "..."],
  "treatment": ["Remove infected leaves", "..."],
  "prevention": ["Crop rotation", "..."],
  "organic_treatment": ["Neem oil", "..."],
  "chemical_treatment": ["Fungicide spray", "..."],
  "timestamp": "2024-01-15T10:30:00"
}
```

### Invalid/Unsupported Image
```json
{
  "success": false,
  "status": "unsupported",
  "message": "Unsupported plant detected...",
  "error": "Unsupported crop"
}
```

## 🚀 Deployment

### Deploy to Render.com (Free Tier)

1. Create `render.yaml` in root:
```yaml
services:
  - type: web
    name: agroguard-backend
    env: python
    buildCommand: pip install -r backend/requirements.txt
    startCommand: gunicorn -w 4 -b 0.0.0.0:$PORT backend.app:app
    envVars:
      - key: GEMINI_API_KEY
        sync: false
      - key: MONGO_URI
        sync: false
      - key: SECRET_KEY
        generateValue: true
```

2. Push to GitHub
3. Connect to Render
4. Add environment variables in Render dashboard

### Deploy to Heroku

```bash
heroku create agroguard-backend
heroku config:set GEMINI_API_KEY=your_key
heroku config:set MONGO_URI=your_mongodb_atlas_uri
git push heroku main
```

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

MIT License - feel free to use in your projects!

## 💬 Support

Having issues? 
- Check the troubleshooting section above
- Open an issue on GitHub
- Review Google Gemini [documentation](https://ai.google.dev/docs)

---

Built with ❤️ for farmers using Google Gemini AI
