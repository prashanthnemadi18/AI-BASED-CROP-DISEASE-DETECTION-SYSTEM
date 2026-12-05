# ⚡ Quick Start Guide - AgroGuard AI

## 🚀 Start Backend & Frontend

### Terminal 1: Backend

```bash
# Navigate to backend
cd d:\Prashanth_N_projects\Final-project\AI-BASED-CROP-DISEASE-DETECTION-SYSTEM\backend

# Start backend
python app.py
```

**Keep this terminal running!**

You should see:
```
✅ Google Gemini AI initialized successfully
✅ AgroGuard AI Backend Starting...
 * Running on http://127.0.0.1:5000
```

---

### Terminal 2: Frontend

```bash
# Navigate to frontend
cd d:\Prashanth_N_projects\Final-project\AI-BASED-CROP-DISEASE-DETECTION-SYSTEM\frontend-react

# Start frontend
npm run dev
```

**Keep this terminal running too!**

You should see:
```
  VITE ready in 500 ms
  ➜  Local:   http://localhost:5173/
```

---

## 🌐 Open Application

Open your browser and go to:
```
http://localhost:5173
```

---

## 🎯 Test Disease Detection (Without Login)

You can test the AI detection **without** registering:

1. Click **"Skip"** or close the login/register popup
2. Go to **"Detect"** page from the menu
3. Upload a plant image (Pepper, Potato, or Tomato leaf)
4. Click **"Analyze Image"**
5. See the AI detection results! 🎉

---

## 📝 Notes:

- **MongoDB not required** - The app works without it! You just can't login/register or save history.
- **Gemini API** - Make sure your API key is in `backend/.env`
- **Keep both terminals running** - Backend + Frontend

---

## 🐛 Common Issues:

### "Cannot connect to backend"
- Make sure backend terminal is still running
- Check you see "Running on http://127.0.0.1:5000"

### "GEMINI_API_KEY not found"
- Check `backend/.env` file exists
- Verify API key is correct

### "MongoDB error"
- **This is OK!** The app works without MongoDB
- Login/Register won't work, but disease detection will work fine

---

## ✅ You're Ready!

Both servers are running → Open http://localhost:5173 → Start detecting plant diseases! 🌾
