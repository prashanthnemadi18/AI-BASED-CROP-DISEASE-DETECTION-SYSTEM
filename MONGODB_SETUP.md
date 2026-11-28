# MongoDB Setup Guide for AgroGuard AI

This guide will help you configure MongoDB for your crop disease detection system.

## 📋 Table of Contents
- [Option 1: Local MongoDB (Development)](#option-1-local-mongodb-development)
- [Option 2: MongoDB Atlas (Cloud/Production)](#option-2-mongodb-atlas-cloudproduction)
- [Configuration](#configuration)
- [Verification](#verification)

---

## Option 1: Local MongoDB (Development)

### Installation

**Windows:**
1. Download MongoDB Community Server from: https://www.mongodb.com/try/download/community
2. Run the installer (choose "Complete" installation)
3. Install as a Windows Service (recommended)
4. MongoDB will start automatically

**Verify Installation:**
```powershell
mongod --version
```

### Configuration
Your `backend/.env` file is already configured for local MongoDB:
```env
MONGO_URI=mongodb://localhost:27017/
MONGO_DB=agroguard_db
```

**No additional changes needed for local development!**

---

## Option 2: MongoDB Atlas (Cloud/Production)

MongoDB Atlas is a free cloud database service, perfect for production deployment.

### Step 1: Create an Atlas Account
1. Go to https://www.mongodb.com/cloud/atlas/register
2. Sign up for a free account
3. Create a new **FREE** cluster (M0 Sandbox)

### Step 2: Configure Database Access
1. In Atlas dashboard, go to **Database Access**
2. Click **Add New Database User**
3. Create a username and strong password
4. Set privileges to **Read and Write to any database**
5. **Save these credentials** - you'll need them!

### Step 3: Configure Network Access
1. Go to **Network Access**
2. Click **Add IP Address**
3. For development: Click **Allow Access from Anywhere** (0.0.0.0/0)
4. For production: Add your specific server IP address

### Step 4: Get Connection String
1. Go to **Database** → Click **Connect** on your cluster
2. Choose **Connect your application**
3. Select **Driver: Python**, **Version: 3.12 or later**
4. Copy the connection string (looks like this):
   ```
   mongodb+srv://<username>:<password>@cluster0.abc123.mongodb.net/?retryWrites=true&w=majority
   ```

### Step 5: Update Your .env File
1. Open `backend/.env`
2. Replace the placeholders in the connection string:
   ```env
   # Comment out local MongoDB
   # MONGO_URI=mongodb://localhost:27017/
   
   # Use MongoDB Atlas
   MONGO_URI=mongodb+srv://yourusername:yourpassword@cluster0.abc123.mongodb.net/?retryWrites=true&w=majority
   MONGO_DB=agroguard_db
   ```

**Example:**
```env
MONGO_URI=mongodb+srv://agroguard:MySecurePass123@cluster0.mongodb.net/?retryWrites=true&w=majority
MONGO_DB=agroguard_db
```

⚠️ **Important:** 
- Replace `<username>` with your database username
- Replace `<password>` with your database password
- Replace `cluster0.abc123.mongodb.net` with your actual cluster URL
- If your password contains special characters (@, :, /, etc.), they must be URL-encoded:
  - `@` → `%40`
  - `:` → `%3A`
  - `/` → `%2F`
  - `%` → `%25`

---

## Configuration File Location

Your MongoDB connection is configured in:
```
backend/.env
```

This file contains:
- **MONGO_URI**: Your database connection string
- **MONGO_DB**: Database name (default: `agroguard_db`)

---

## Verification

### Test Your Connection

1. Navigate to the backend directory:
   ```powershell
   cd "c:\Users\Bhuvan S\OneDrive\Desktop\Final year project-1\AI-BASED-CROP-DISEASE-DETECTION-SYSTEM\backend"
   ```

2. Start Python and test:
   ```powershell
   python
   ```

3. Run these commands:
   ```python
   from database import ping, get_db
   
   # Test connection
   if ping():
       print("✅ MongoDB connected successfully!")
       db = get_db()
       print(f"Database: {db.name}")
       print(f"Collections: {db.list_collection_names()}")
   else:
       print("❌ MongoDB connection failed!")
   ```

4. Exit Python:
   ```python
   exit()
   ```

### Start the Backend Server
```powershell
python app.py
```

You should see:
```
Connected to MongoDB at mongodb://localhost:27017/ (db=agroguard_db)
Running on http://0.0.0.0:5000
```

---

## Database Structure

Your application will automatically create these collections:

### 1. **users** Collection
Stores registered user accounts:
- `email` (unique)
- `name`
- `password` (hashed)
- `token` (authentication)
- `createdAt`

### 2. **detections** Collection
Stores crop disease detection results:
- `email` (user reference)
- `plantType`
- `disease`
- `confidence`
- `imagePath`
- `timestamp`
- `treatments` (recommended solutions)

Indexes are automatically created for optimal query performance.

---

## Troubleshooting

### Connection Failed
1. **Local MongoDB:**
   - Ensure MongoDB service is running
   - Check if port 27017 is available
   - Verify `MONGO_URI=mongodb://localhost:27017/`

2. **MongoDB Atlas:**
   - Verify credentials are correct
   - Check network access whitelist
   - Ensure special characters in password are URL-encoded
   - Test internet connectivity

### Authentication Error
- Double-check username and password
- Ensure database user has correct privileges
- URL-encode special characters in password

### Timeout Error
- Check firewall settings
- Verify IP address is whitelisted in Atlas
- Test internet connection

---

## Security Best Practices

✅ **DO:**
- Keep `.env` file secure (never commit to Git)
- Use strong passwords for MongoDB users
- Restrict IP access in production
- Regularly rotate credentials
- Use MongoDB Atlas for production (includes backups)

❌ **DON'T:**
- Share your `.env` file
- Commit credentials to version control
- Use default passwords
- Allow 0.0.0.0/0 in production

---

## Next Steps

1. ✅ Configure MongoDB (you're here!)
2. Install Python dependencies: `pip install -r requirements.txt`
3. Start backend server: `python app.py`
4. Test API endpoints
5. Configure frontend `.env` to point to backend

---

## Need Help?

- **MongoDB Documentation:** https://docs.mongodb.com/
- **MongoDB Atlas Tutorial:** https://docs.atlas.mongodb.com/getting-started/
- **Python pymongo Guide:** https://pymongo.readthedocs.io/

