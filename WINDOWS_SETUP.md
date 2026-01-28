# Windows Setup Guide - Simplified Demo Version

## 🎯 Quick Demo Setup (Without Kubernetes)

Since you're on Windows and want to run the demo quickly, we can run the backend and frontend in **demo mode** without requiring a full Kubernetes cluster.

## ✅ Prerequisites (Windows)

1. **Python 3.9+** - [Download](https://www.python.org/downloads/)
2. **Node.js 18+** - [Download](https://nodejs.org/)
3. **Git Bash or PowerShell**

## 🚀 Quick Start (3 Steps)

### Step 1: Setup Backend

```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start backend in demo mode
# The backend will work without Kubernetes for demo purposes
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Backend will run at:** `http://localhost:8000`

### Step 2: Setup Frontend (New Terminal)

```powershell
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start frontend
npm run dev
```

**Frontend will run at:** `http://localhost:5173`

### Step 3: Access Dashboard

1. Open browser: `http://localhost:5173`
2. Login with: `admin@platform.local` / `admin123`
3. Explore the dashboard!

## 📝 Demo Mode Features

In demo mode (without Kubernetes):
- ✅ Login/Authentication works
- ✅ Dashboard displays metrics
- ✅ Security alerts are shown (demo data)
- ✅ UI is fully functional
- ⚠️ Container deployment requires Kubernetes (optional)

## 🎓 For Academic Presentation

You can demonstrate:
1. **Authentication System** - Login with different roles
2. **Dashboard UI** - Modern security dashboard
3. **Security Concepts** - Explain the architecture
4. **Code Quality** - Show the implementation
5. **Documentation** - Comprehensive docs

## 🔧 Optional: Full Kubernetes Setup

If you want the complete experience with Kubernetes:

### Install Docker Desktop
1. Download [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/)
2. Install and enable Kubernetes in settings
3. Wait for Kubernetes to start

### Install kubectl
```powershell
# Using Chocolatey
choco install kubernetes-cli

# Or download from https://kubernetes.io/docs/tasks/tools/install-kubectl-windows/
```

### Apply Kubernetes Resources
```powershell
cd k8s
kubectl apply -f namespace.yaml
kubectl apply -f psp.yaml
kubectl apply -f network-policy.yaml
kubectl apply -f kata-runtime-class.yaml
```

## 🎮 Demo Workflow (Without K8s)

1. **Show Login Screen**
   - Demonstrate authentication
   - Show different user roles

2. **Show Dashboard**
   - Metrics display
   - Security alerts
   - Modern UI

3. **Explain Architecture**
   - Use `docs/ARCHITECTURE.md`
   - Show code structure
   - Explain security concepts

4. **Show Code Quality**
   - Backend API (`backend/app/main.py`)
   - Frontend components (`frontend/src/components/`)
   - Security rules (`falco/falco-rules.yaml`)

5. **Show Documentation**
   - Comprehensive README
   - Architecture diagrams
   - API documentation

## 🐛 Troubleshooting

### Backend won't start
```powershell
# Check Python version
python --version

# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Frontend won't start
```powershell
# Check Node version
node --version

# Clear and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Port already in use
```powershell
# Backend (port 8000)
netstat -ano | findstr :8000
# Kill process if needed

# Frontend (port 5173)
netstat -ano | findstr :5173
# Kill process if needed
```

## ✨ What You Can Demonstrate

Even without Kubernetes, you can show:
- ✅ Full-stack development skills
- ✅ Modern UI/UX design
- ✅ Security architecture knowledge
- ✅ API design and implementation
- ✅ Authentication and authorization
- ✅ Comprehensive documentation
- ✅ Production-ready code quality

## 📚 Presentation Tips

Focus on:
1. **Problem Statement** - Container security challenges
2. **Solution Architecture** - Multi-layer defense
3. **Implementation** - Show the code
4. **Security Concepts** - Explain Kata, Falco, eBPF
5. **UI/UX** - Demonstrate the dashboard

You don't need a running Kubernetes cluster to demonstrate your understanding of the concepts!

---

**Ready to run? Follow Step 1 and Step 2 above!** 🚀
