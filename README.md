# Hardened Container Virtualization Platform with Runtime Threat Detection & Sandboxing

## 🎯 Project Overview

A production-grade security platform that runs containerized workloads in hardened, sandboxed runtimes with real-time threat detection capabilities. Built for academic demonstration and enterprise security requirements.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Web Dashboard (React)                     │
│              Real-time Security Monitoring UI                │
└─────────────────┬───────────────────────────────────────────┘
                  │ REST API
┌─────────────────▼───────────────────────────────────────────┐
│              Backend Control Plane (FastAPI)                 │
│  - Container Management  - Security Alerts  - RBAC          │
└─────────────────┬───────────────────────────────────────────┘
                  │
    ┌─────────────┼─────────────┐
    │             │             │
┌───▼────┐  ┌────▼─────┐  ┌───▼──────┐
│ K8s    │  │  Falco   │  │  Kata    │
│ API    │  │  eBPF    │  │Containers│
└────────┘  └──────────┘  └──────────┘
```

## 🔐 Security Features

### Infrastructure Layer
- **Kubernetes Orchestration**: Pod security policies, network policies
- **containerd Runtime**: Secure container runtime with namespace isolation
- **Kata Containers**: Hardware-virtualized sandboxing for untrusted workloads
- **Linux Security**: namespaces, cgroups, seccomp, AppArmor profiles

### Runtime Threat Detection (Falco)
- **eBPF-based Monitoring**: Kernel-level syscall monitoring
- **Threat Detection**:
  - Privilege escalation attempts
  - Suspicious file access (e.g., /etc/shadow, /etc/passwd)
  - Unexpected network connections
  - Shell spawning in containers
  - Binary execution from /tmp
- **Real-time Alerts**: JSON-formatted security events

### Automated Response
- Auto-kill containers on critical threats
- Container isolation (network quarantine)
- Incident logging and audit trail
- Alert escalation system

## 📁 Project Structure

```
hardened-container-platform/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI application
│   │   ├── models.py            # Data models
│   │   ├── auth.py              # RBAC authentication
│   │   ├── k8s_manager.py       # Kubernetes operations
│   │   ├── falco_client.py      # Falco integration
│   │   └── threat_handler.py    # Automated response
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Login.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   ├── ContainerList.jsx
│   │   │   ├── SecurityAlerts.jsx
│   │   │   └── DeployWorkload.jsx
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
├── k8s/
│   ├── namespace.yaml
│   ├── psp.yaml               # Pod Security Policy
│   ├── network-policy.yaml
│   ├── kata-runtime-class.yaml
│   ├── falco-deployment.yaml
│   └── sample-workloads/
│       ├── normal-pod.yaml
│       └── sandboxed-pod.yaml
├── falco/
│   ├── falco-rules.yaml       # Custom security rules
│   └── falco-config.yaml
├── scripts/
│   ├── setup-cluster.sh       # Local K8s setup
│   ├── install-kata.sh        # Kata Containers setup
│   ├── install-falco.sh       # Falco installation
│   └── demo-attack.sh         # Demo threat scenarios
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API_DOCUMENTATION.md
│   ├── SECURITY_CONCEPTS.md
│   └── DEMO_GUIDE.md
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- **Operating System**: Linux (Ubuntu 20.04+ recommended)
- **Hardware**: 8GB RAM minimum, 4 CPU cores
- **Software**:
  - Docker 20.10+
  - Kubernetes (minikube/kind) 1.24+
  - kubectl
  - Python 3.9+
  - Node.js 18+

### Installation

#### 1. Setup Kubernetes Cluster

```bash
# Install minikube
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube

# Start cluster with containerd
minikube start --driver=docker --container-runtime=containerd --cpus=4 --memory=6144

# Verify cluster
kubectl cluster-info
```

#### 2. Install Kata Containers

```bash
cd scripts
chmod +x install-kata.sh
./install-kata.sh

# Verify Kata runtime
kubectl get runtimeclass
```

#### 3. Install Falco

```bash
chmod +x install-falco.sh
./install-falco.sh

# Verify Falco is running
kubectl get pods -n falco
```

#### 4. Deploy Backend API

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export KUBECONFIG=~/.kube/config
export FALCO_ENDPOINT=http://localhost:8765

# Run backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

#### 5. Deploy Frontend Dashboard

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at: `http://localhost:5173`

#### 6. Apply Kubernetes Resources

```bash
cd k8s

# Create namespace
kubectl apply -f namespace.yaml

# Apply security policies
kubectl apply -f psp.yaml
kubectl apply -f network-policy.yaml

# Deploy Kata runtime class
kubectl apply -f kata-runtime-class.yaml
```

## 🎮 Usage

### 1. Login to Dashboard

- Navigate to `http://localhost:5173`
- Default credentials:
  - **Admin**: `admin@platform.local` / `admin123`
  - **Operator**: `operator@platform.local` / `operator123`

### 2. Deploy Container Workload

**Normal Container:**
```bash
kubectl apply -f k8s/sample-workloads/normal-pod.yaml
```

**Sandboxed Container (Kata):**
```bash
kubectl apply -f k8s/sample-workloads/sandboxed-pod.yaml
```

Or use the Dashboard:
- Click "Deploy Workload"
- Select image (e.g., `nginx:latest`)
- Choose runtime: Normal or Sandboxed
- Click Deploy

### 3. Monitor Security Alerts

The dashboard displays real-time alerts from Falco:
- **Critical**: Red alerts (auto-response triggered)
- **Warning**: Yellow alerts (logged)
- **Info**: Blue alerts (monitoring)

### 4. Simulate Threat (Demo)

```bash
cd scripts
chmod +x demo-attack.sh
./demo-attack.sh
```

This will:
1. Deploy a test container
2. Execute suspicious commands (privilege escalation, file access)
3. Trigger Falco alerts
4. Demonstrate automated response

## 📊 API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout

### Container Management
- `GET /api/containers` - List all containers
- `POST /api/containers/deploy` - Deploy new container
- `DELETE /api/containers/{id}` - Kill container
- `POST /api/containers/{id}/isolate` - Isolate container

### Security Alerts
- `GET /api/alerts` - Get security alerts
- `GET /api/alerts/realtime` - WebSocket for real-time alerts
- `POST /api/alerts/{id}/acknowledge` - Acknowledge alert

### System Status
- `GET /api/status` - Platform health status
- `GET /api/metrics` - Security metrics

See [API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) for detailed API specs.

## 🔬 Demo Workflow (For Viva)

### Scenario 1: Normal Workload Deployment
1. Login to dashboard
2. Deploy nginx container (normal runtime)
3. Show container running in dashboard
4. Verify in Kubernetes: `kubectl get pods`

### Scenario 2: Sandboxed Workload
1. Deploy untrusted workload with Kata runtime
2. Show sandbox isolation in dashboard
3. Explain hardware virtualization benefits
4. Compare resource overhead

### Scenario 3: Threat Detection
1. Deploy test container
2. Execute: `kubectl exec -it <pod> -- cat /etc/shadow`
3. Show Falco alert in dashboard (real-time)
4. Explain syscall monitoring with eBPF

### Scenario 4: Automated Response
1. Trigger critical threat (privilege escalation)
2. Show automatic container termination
3. Display incident log
4. Explain response workflow

### Scenario 5: Security Metrics
1. Show dashboard metrics:
   - Total containers: X
   - Sandboxed: Y
   - Alerts (24h): Z
   - Threats blocked: N
2. Explain security posture

## 🛡️ Security Concepts Explained

### 1. Container Isolation
- **Namespaces**: PID, Network, Mount, UTS, IPC, User
- **cgroups**: Resource limits (CPU, memory, I/O)
- **Capabilities**: Dropped dangerous capabilities (CAP_SYS_ADMIN, etc.)

### 2. Kata Containers
- Lightweight VMs for each container
- Hardware-enforced isolation
- Separate kernel per workload
- Protection against kernel exploits

### 3. Falco Runtime Security
- **eBPF**: Kernel-level monitoring without modules
- **Syscall Tracing**: Monitors all system calls
- **Rule Engine**: Detects anomalous behavior
- **Low Overhead**: <1% CPU impact

### 4. Defense in Depth
- Layer 1: Pod Security Policies
- Layer 2: Network Policies
- Layer 3: Runtime Monitoring (Falco)
- Layer 4: Automated Response

## 🧪 Testing

### Unit Tests
```bash
cd backend
pytest tests/
```

### Integration Tests
```bash
cd backend
pytest tests/integration/
```

### Security Tests
```bash
# Test Falco rules
cd scripts
./test-falco-rules.sh

# Test automated response
./test-auto-response.sh
```

## 📚 Documentation

- [Architecture Deep Dive](docs/ARCHITECTURE.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
- [Security Concepts](docs/SECURITY_CONCEPTS.md)
- [Demo Guide](docs/DEMO_GUIDE.md)

## 🎓 Academic Context

This project demonstrates:
- **Cloud Security**: Multi-layer defense, zero-trust architecture
- **Container Security**: Isolation, sandboxing, runtime protection
- **Threat Detection**: eBPF, syscall monitoring, behavioral analysis
- **Automation**: Security orchestration and automated response (SOAR)
- **Full-Stack Development**: REST APIs, real-time dashboards, K8s integration

## 🔧 Troubleshooting

### Kata Containers Not Working
```bash
# Check runtime class
kubectl get runtimeclass

# Verify Kata installation
kata-runtime --version

# Check node labels
kubectl get nodes --show-labels
```

### Falco Not Detecting Events
```bash
# Check Falco logs
kubectl logs -n falco -l app=falco

# Verify eBPF probe
kubectl exec -n falco -it <falco-pod> -- falco-driver-loader

# Test with sample event
kubectl exec -it <pod> -- cat /etc/shadow
```

### Backend API Connection Issues
```bash
# Check kubeconfig
echo $KUBECONFIG

# Test K8s connectivity
kubectl get pods

# Verify Falco endpoint
curl http://localhost:8765/healthz
```

## 🚀 Future Enhancements

- [ ] Multi-cluster support
- [ ] Machine learning-based anomaly detection
- [ ] Integration with SIEM (Splunk, ELK)
- [ ] Compliance reporting (PCI-DSS, HIPAA)
- [ ] Container image scanning (Trivy, Clair)
- [ ] Network traffic analysis
- [ ] Forensics and incident response tools

## 📄 License

MIT License - See LICENSE file

## 👥 Contributors

Final Year Project - Cloud Security & Virtualization

## 📞 Support

For issues and questions:
- Check [Troubleshooting](#-troubleshooting)
- Review [Documentation](docs/)
- Open an issue on GitHub

---

**Built with ❤️ for Cloud Security Education**
