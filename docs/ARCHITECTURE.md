# Architecture Diagram - Hardened Container Platform

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         WEB DASHBOARD (React + Vite)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │   Metrics    │  │  Containers  │  │   Alerts     │  │   Deploy     │   │
│  │  Dashboard   │  │     List     │  │   Monitor    │  │   Workload   │   │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘   │
│                     Real-time Updates via WebSocket                         │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │ REST API (HTTPS)
                                 │
┌────────────────────────────────▼────────────────────────────────────────────┐
│                      BACKEND CONTROL PLANE (FastAPI)                        │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │  Authentication & RBAC (JWT)                                         │  │
│  │  Roles: Admin | Operator | Viewer                                   │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│  ┌─────────────────┐  ┌──────────────────┐  ┌───────────────────────┐     │
│  │  K8s Manager    │  │  Falco Client    │  │  Threat Handler       │     │
│  │  - Deploy       │  │  - Parse Alerts  │  │  - Auto Kill          │     │
│  │  - List         │  │  - Stream Events │  │  - Auto Isolate       │     │
│  │  - Delete       │  │  - Statistics    │  │  - Log Incidents      │     │
│  │  - Isolate      │  │                  │  │                       │     │
│  └────────┬────────┘  └────────┬─────────┘  └───────────┬───────────┘     │
└───────────┼────────────────────┼────────────────────────┼──────────────────┘
            │                    │                        │
            │                    │                        │
┌───────────▼────────────────────▼────────────────────────▼──────────────────┐
│                        KUBERNETES CLUSTER                                   │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │  Security Policies                                                   │  │
│  │  • Pod Security Policy (restricted)                                 │  │
│  │  • Network Policies (default-deny)                                  │  │
│  │  • Security Contexts (non-root, dropped caps)                       │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│  ┌─────────────────────┐              ┌─────────────────────┐              │
│  │  Normal Containers  │              │ Kata Sandboxed      │              │
│  │  ┌───────────────┐  │              │  ┌───────────────┐  │              │
│  │  │   nginx-1     │  │              │  │   nginx-2     │  │              │
│  │  │ (containerd)  │  │              │  │  (Kata VM)    │  │              │
│  │  └───────────────┘  │              │  │  ┌─────────┐  │  │              │
│  │  ┌───────────────┐  │              │  │  │Guest OS │  │  │              │
│  │  │   app-1       │  │              │  │  └─────────┘  │  │              │
│  │  │ (containerd)  │  │              │  └───────────────┘  │              │
│  │  └───────────────┘  │              │                     │              │
│  └─────────────────────┘              └─────────────────────┘              │
│           │                                     │                           │
│           └─────────────────┬───────────────────┘                           │
│                             │                                               │
│  ┌──────────────────────────▼──────────────────────────────────────────┐   │
│  │                    Falco DaemonSet (eBPF)                           │   │
│  │  ┌────────────────────────────────────────────────────────────┐    │   │
│  │  │  Runtime Security Monitoring                               │    │   │
│  │  │  • Syscall monitoring (eBPF probe)                         │    │   │
│  │  │  • Privilege escalation detection                          │    │   │
│  │  │  • Sensitive file access monitoring                        │    │   │
│  │  │  • Network threat detection                                │    │   │
│  │  │  • Container escape attempts                               │    │   │
│  │  └────────────────────────────────────────────────────────────┘    │   │
│  │                             │                                       │   │
│  │                             ▼                                       │   │
│  │                    JSON Security Alerts                             │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────────────┘

                                    │
                                    ▼
                        
┌─────────────────────────────────────────────────────────────────────────────┐
│                      AUTOMATED THREAT RESPONSE                              │
│                                                                              │
│  ┌──────────────┐       ┌──────────────┐       ┌──────────────┐           │
│  │  CRITICAL    │  -->  │  AUTO KILL   │  -->  │  Log Event   │           │
│  │   Alert      │       │  Container   │       │  Update UI   │           │
│  └──────────────┘       └──────────────┘       └──────────────┘           │
│                                                                              │
│  ┌──────────────┐       ┌──────────────┐       ┌──────────────┐           │
│  │  WARNING     │  -->  │  ISOLATE     │  -->  │  Log Event   │           │
│  │   Alert      │       │  (Network)   │       │  Update UI   │           │
│  └──────────────┘       └──────────────┘       └──────────────┘           │
│                                                                              │
│  ┌──────────────┐       ┌──────────────┐                                   │
│  │  INFO        │  -->  │  LOG ONLY    │                                   │
│  │   Alert      │       │              │                                   │
│  └──────────────┘       └──────────────┘                                   │
└─────────────────────────────────────────────────────────────────────────────┘


═══════════════════════════════════════════════════════════════════════════════
                            DATA FLOW SUMMARY
═══════════════════════════════════════════════════════════════════════════════

1. USER ACTION (Dashboard)
   ↓
2. REST API REQUEST (FastAPI)
   ↓
3. KUBERNETES OPERATION (Deploy/Delete/Isolate)
   ↓
4. FALCO MONITORING (eBPF Syscall Tracking)
   ↓
5. SECURITY ALERT GENERATION (JSON)
   ↓
6. THREAT HANDLER EVALUATION (Severity-based)
   ↓
7. AUTOMATED RESPONSE (Kill/Isolate/Log)
   ↓
8. WEBSOCKET UPDATE (Real-time Dashboard)


═══════════════════════════════════════════════════════════════════════════════
                         SECURITY LAYERS
═══════════════════════════════════════════════════════════════════════════════

Layer 1: APPLICATION SECURITY
  • JWT Authentication
  • Role-Based Access Control (RBAC)
  • Input Validation

Layer 2: INFRASTRUCTURE SECURITY
  • Pod Security Policies
  • Network Policies (Default-Deny)
  • Security Contexts (Non-root, Dropped Capabilities)

Layer 3: RUNTIME SECURITY
  • Falco eBPF Monitoring
  • Syscall-level Detection
  • Behavioral Analysis

Layer 4: ISOLATION SECURITY
  • Kata Containers (Hardware Virtualization)
  • Separate Kernel per Workload
  • VM-level Isolation

Layer 5: RESPONSE SECURITY
  • Automated Threat Response
  • Container Termination
  • Network Isolation
  • Incident Logging


═══════════════════════════════════════════════════════════════════════════════
                         TECHNOLOGY STACK
═══════════════════════════════════════════════════════════════════════════════

Frontend:
  • React 18
  • Vite
  • Axios
  • React Router
  • Lucide Icons

Backend:
  • Python 3.9+
  • FastAPI
  • Uvicorn
  • Kubernetes Python Client
  • JWT (python-jose)

Infrastructure:
  • Kubernetes 1.24+
  • containerd
  • Kata Containers
  • Falco 0.36+

Security:
  • eBPF
  • Namespaces
  • cgroups
  • seccomp
  • AppArmor
```
