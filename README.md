# 🌾 AgroGuard AI - Smart Crop Disease Detection System

AI-powered crop disease detection using CNN with intelligent image analysis.

## 📋 Project Overview

Crop diseases are a major challenge in agriculture, causing 20–40% crop loss worldwide every year. AgroGuard AI provides an intelligent solution by combining:

- Deep Learning for plant disease detection
- Computer Vision for leaf image analysis
- Voice Assistant (Hey Agri) with Kannada language support
- Intelligent Chatbot for farming guidance

## 📁 Project Structure

```
AgroGuard-AI/
├── frontend/              # Frontend (HTML/CSS/JS)
│   ├── index.html
│   ├── css/style.css
│   └── js/main.js
│
├── backend/               # Backend (Flask API)
│   ├── app.py            # Main Flask application (Production-ready)
│   ├── train_model.py    # CNN training script
│   ├── prepare_dataset.py # Dataset preparation
│   ├── requirements.txt
│   ├── model/            # Trained model (generated)
│   └── uploads/          # Temporary uploads
│
└── dataset/              # Training data (generated)
    ├── train/
    └── test/
```

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+** and **Node.js 16+** installed
2. **MongoDB** running (local or MongoDB Atlas)
3. **Google Gemini API Key** (free - get it from [Google AI Studio](https://makersuite.google.com/app/apikey))

### Step 1: Setup Backend

```bash
# Navigate to backend folder
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
copy .env.example .env  # Windows
# cp .env.example .env  # macOS/Linux

# Edit .env and add your GEMINI_API_KEY
notepad .env  # Windows
# nano .env  # macOS/Linux

# Start backend server
python app.py
```

Backend runs on `http://localhost:5000`

### Step 2: Setup Frontend

```bash
# Open new terminal
cd frontend-react

# Install dependencies
npm install

# Configure environment
copy .env.example .env  # Windows
# cp .env.example .env  # macOS/Linux

# Start development server
npm run dev
```

Frontend runs on `http://localhost:5173`

### Step 3: Open Application

Visit `http://localhost:5173` in your browser and start detecting crop diseases! 🌾

📖 **Detailed setup instructions:** See [SETUP_GUIDE.md](SETUP_GUIDE.md)

## 🦠 Supported Crops & Diseases

### 🌶️ Vegetables
- **Pepper (Bell):** Bacterial Spot, Healthy
- **Potato:** Early Blight, Late Blight, Healthy
- **Tomato:** Bacterial Spot, Early Blight, Late Blight, Leaf Mold, Septoria Leaf Spot, Spider Mites, Target Spot, Mosaic Virus, Yellow Leaf Curl Virus, Healthy
- **Cucumber, Cabbage, Cauliflower, Brinjal, Chili, Okra, Beans, Peas, Carrot, Radish, Spinach, Lettuce**

### 🌾 Field Crops
- **Rice:** Blast, Brown Spot, Bacterial Blight, Sheath Blight, Healthy
- **Wheat:** Rust, Powdery Mildew, Leaf Blight, Smut, Healthy
- **Corn:** Leaf Blight, Gray Leaf Spot, Common Rust, Healthy
- **Cotton:** Bacterial Blight, Leaf Curl, Wilt, Healthy
- **Sugarcane:** Red Rot, Smut, Rust, Healthy
- **Soybean:** Rust, Bacterial Blight, Leaf Spot, Healthy
- **Groundnut:** Leaf Spot, Rust, Collar Rot, Healthy

### 🍎 Fruits
- **Apple:** Scab, Black Rot, Cedar Apple Rust, Healthy
- **Grape:** Black Rot, Leaf Blight, Powdery Mildew, Healthy
- **Orange, Banana, Mango, Guava, Papaya, Strawberry**

**Total: 32+ Crops Supported!** 🌱

The AI can detect diseases in any crop - just upload a clear leaf image!

## 🛠️ Tech Stack

- **Frontend:** React.js with Vite, TailwindCSS, Framer Motion
- **Backend:** Flask with Google Gemini AI, MongoDB, JWT Authentication
- **AI Model:** Google Gemini 1.5 Flash (Vision + Chatbot)
- **Database:** MongoDB (Local or MongoDB Atlas)
- **Authentication:** JWT (JSON Web Tokens)
- **Deployment:** Render, Heroku compatible

## 📝 API Endpoints

### Authentication
- `POST /api/register` - Register new user
- `POST /api/login` - User login
- `GET /api/me` - Get current user (requires auth)
- `PATCH /api/profile` - Update profile (requires auth)

### Disease Detection
- `POST /api/predict` - Analyze crop image with Google Gemini AI
- `GET /api/detections` - Get detection history (requires auth)
- `POST /api/detections` - Save detection (requires auth)
- `DELETE /api/detections` - Clear history (requires auth)

### Chatbot
- `POST /api/chatbot/message` - Chat with Gemini AI assistant
- `GET /api/chatbot/quick-questions` - Get suggested questions

### System
- `GET /api/health` - Check server and AI model status

## ⭐ Key Features

- 🤖 **AI-Powered Detection** - Google Gemini Vision API for accurate disease identification
- 🌿 **Multi-Crop Support** - Pepper, Potato, and Tomato plants
- 📷 **Image Upload & Camera** - Easy image capture and analysis
- 🎯 **High Accuracy** - Confidence scoring and severity assessment
- 💊 **Treatment Recommendations** - Organic and chemical treatment options
- 🛡️ **Prevention Tips** - Expert advice to prevent diseases
- 💬 **Intelligent Chatbot** - Google Gemini AI assistant for farming guidance
- 👤 **User Authentication** - Secure JWT-based login system
- 📊 **Detection History** - Track and analyze past detections
- 📈 **Analytics Dashboard** - Visual charts and statistics
- 📄 **PDF Reports** - Download detailed detection reports
- 🔒 **Production Ready** - Error handling, validation, and security
- ⚡ **Fast Response** - Optimized for quick disease analysis

## 🌍 Impact

AgroGuard AI helps:

- Farmers detect diseases early
- Reduce crop losses
- Improve agricultural productivity
- Promote AI-based smart farming solutions

Built with ❤️ for farmers
