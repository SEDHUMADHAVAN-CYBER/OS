# 🚀 RUNNING YOUR APPLICATION

## ✅ Current Status

**Backend:** Installing dependencies... (in progress)
**Frontend:** Installing dependencies... (in progress)

---

## 📋 What's Happening Now

### Terminal 1: Backend Setup
```
Location: backend/
Status: Installing Python packages (fastapi, uvicorn, kubernetes, etc.)
This may take 2-5 minutes depending on your internet speed
```

### Terminal 2: Frontend Setup  
```
Location: frontend/
Status: Installing Node packages (react, vite, axios, etc.)
This may take 1-3 minutes depending on your internet speed
```

---

## ⏳ Next Steps (After Installation Completes)

### Step 1: Start Backend Server
Once pip install completes, run:
```powershell
cd backend
.\venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**You'll see:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

### Step 2: Start Frontend Server (New Terminal)
Once npm install completes, run:
```powershell
cd frontend
npm run dev
```

**You'll see:**
```
  VITE v5.0.8  ready in XXX ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

### Step 3: Access Dashboard
Open your browser and go to:
```
http://localhost:5173
```

Login with:
- **Email:** admin@platform.local
- **Password:** admin123

---

## 🎯 Quick Commands (Copy-Paste Ready)

### Start Backend
```powershell
cd "c:\Users\ASUS\OneDrive\Desktop\temp proj\OS\backend"
.\venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Start Frontend (New Terminal)
```powershell
cd "c:\Users\ASUS\OneDrive\Desktop\temp proj\OS\frontend"
npm run dev
```

---

## ✨ What You'll See

### Backend Console
```
INFO:     Will watch for changes in these directories: ['...']
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [XXXX] using WatchFiles
INFO:     Started server process [XXXX]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Frontend Console
```
  VITE v5.0.8  ready in 523 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h to show help
```

### Dashboard (Browser)
- Modern dark theme interface
- Login screen with quick login buttons
- Security metrics dashboard
- Container management
- Real-time alerts

---

## 🐛 If Something Goes Wrong

### Backend Issues
```powershell
# Check if port 8000 is in use
netstat -ano | findstr :8000

# If needed, kill the process
taskkill /PID <process_id> /F

# Reinstall dependencies
cd backend
.\venv\Scripts\activate
pip install --upgrade -r requirements.txt
```

### Frontend Issues
```powershell
# Check if port 5173 is in use
netstat -ano | findstr :5173

# Clear and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Can't Access Dashboard
1. Make sure both backend AND frontend are running
2. Check backend at: http://localhost:8000/health
3. Check frontend at: http://localhost:5173
4. Clear browser cache or use incognito mode

---

## 📚 Documentation

- **QUICK_START.md** - Detailed startup guide
- **WINDOWS_SETUP.md** - Windows-specific help
- **docs/DEMO_GUIDE.md** - Presentation reference
- **README.md** - Complete documentation

---

## 🎓 For Your Demo

Once running, you can demonstrate:
1. ✅ Authentication system (3 user roles)
2. ✅ Modern security dashboard
3. ✅ Real-time metrics display
4. ✅ Security alerts visualization
5. ✅ Clean, professional UI
6. ✅ Production-quality code

---

## ⏱️ Installation Progress

**Typical installation times:**
- Backend (pip): 2-5 minutes
- Frontend (npm): 1-3 minutes
- **Total:** ~5-8 minutes

**Be patient!** The first install always takes longer.

---

## ✅ Success Indicators

**Backend Ready:**
- Console shows "Application startup complete"
- http://localhost:8000/health returns {"status": "healthy"}

**Frontend Ready:**
- Console shows "Local: http://localhost:5173/"
- Browser can access the login page

---

## 🎉 You're Almost There!

The installations are running in the background. Once they complete:
1. Start the backend server
2. Start the frontend server  
3. Open http://localhost:5173
4. Login and explore!

**Check the terminals for completion messages!**

---

**Need help? Check QUICK_START.md or WINDOWS_SETUP.md** 🚀
