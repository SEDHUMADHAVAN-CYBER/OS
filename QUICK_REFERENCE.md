# 🎯 QUICK REFERENCE CARD

## 🔗 URLs
- **Dashboard**: http://localhost:5173
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 🔐 Login Credentials

### Admin (Full Access)
```
admin@platform.local / admin123
```

### Operator (Deploy & Manage)
```
operator@platform.local / operator123
```

### Viewer (Read Only)
```
viewer@platform.local / viewer123
```

## 📦 Quick Deploy Samples

### Sample 1: NGINX
```
Name: nginx-demo
Image: nginx:alpine
Runtime: Normal
```

### Sample 2: Secure App
```
Name: secure-app
Image: alpine:latest
Runtime: Sandboxed (Kata)
```

### Sample 3: Redis
```
Name: redis-cache
Image: redis:7-alpine
Runtime: Normal
```

### Sample 4: Python
```
Name: python-app
Image: python:3.11-slim
Runtime: Sandboxed (Kata)
```

### Sample 5: Node.js
```
Name: nodejs-api
Image: node:18-alpine
Runtime: Normal
```

## ✅ Status
- ✅ Backend Running
- ✅ Frontend Running
- ✅ Deployment Working
- ✅ Authentication Working
- ✅ Alerts Working

## 🎓 Demo Flow
1. Login → Dashboard
2. Deploy Normal Container
3. Deploy Sandboxed Container
4. View Container List
5. Check Security Alerts
6. Explain Architecture

## 📝 Key Features
- JWT Authentication
- Role-Based Access Control
- Container Deployment (Demo Mode)
- Security Alert Monitoring
- Real-time Dashboard
- Modern UI/UX

## 🛡️ Security Concepts
- **Kata Containers**: Hardware isolation
- **Falco**: eBPF monitoring
- **Defense in Depth**: Multi-layer security
- **Automated Response**: SOAR capabilities

---
**Ready to demo! Start at http://localhost:5173** 🚀
