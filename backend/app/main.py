from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
import logging
import asyncio
from typing import List
import os

from .models import (
    UserLogin, Token, UserResponse,
    ContainerDeployRequest, ContainerInfo, ContainerListResponse,
    FalcoAlert, AlertListResponse, AlertAcknowledge,
    SystemMetrics, PlatformStatus, ThreatResponse,
    IsolateContainerRequest, ErrorResponse, ThreatSeverity
)
from .auth import (
    authenticate_user, create_access_token,
    get_current_user, require_admin, require_operator, require_viewer
)
from .k8s_manager import KubernetesManager
from .falco_client import FalcoClient
from .threat_handler import ThreatHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Hardened Container Platform API",
    description="Security platform for containerized workloads with runtime threat detection",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize managers
try:
    k8s_manager = KubernetesManager()
    logger.info("Kubernetes manager initialized")
except Exception as e:
    logger.error(f"Failed to initialize Kubernetes manager: {e}")
    k8s_manager = None

falco_client = FalcoClient(
    falco_endpoint=os.getenv("FALCO_ENDPOINT", "http://localhost:8765")
)
logger.info("Falco client initialized")

# Initialize threat handler
if k8s_manager:
    threat_handler = ThreatHandler(k8s_manager, falco_client)
    logger.info("Threat handler initialized")
else:
    threat_handler = None
    logger.warning("Threat handler not initialized (Kubernetes unavailable)")


# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Failed to send message to WebSocket: {e}")


ws_manager = ConnectionManager()

# Demo mode: In-memory container storage
demo_containers_store = []



# ============================================================================
# AUTHENTICATION ENDPOINTS
# ============================================================================

@app.post("/api/auth/login", response_model=Token)
async def login(user_login: UserLogin):
    """Authenticate user and return JWT token"""
    user = authenticate_user(user_login.email, user_login.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )
    
    access_token = create_access_token(
        data={"sub": user["email"], "role": user["role"].value}
    )
    
    user_response = UserResponse(
        id=user["id"],
        email=user["email"],
        name=user["name"],
        role=user["role"]
    )
    
    logger.info(f"User logged in: {user['email']}")
    
    return Token(access_token=access_token, user=user_response)


@app.post("/api/auth/logout")
async def logout(current_user: UserResponse = Depends(get_current_user)):
    """Logout user (client should discard token)"""
    logger.info(f"User logged out: {current_user.email}")
    return {"message": "Logged out successfully"}


@app.get("/api/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: UserResponse = Depends(get_current_user)):
    """Get current user information"""
    return current_user


# ============================================================================
# CONTAINER MANAGEMENT ENDPOINTS
# ============================================================================

@app.get("/api/containers", response_model=ContainerListResponse)
async def list_containers(namespace: str = None):
    """List all containers - DEMO MODE"""
    # Return demo container data
    from .models import ContainerStatus, RuntimeType
    
    demo_containers = [
        ContainerInfo(
            id="container-001",
            name="nginx-demo",
            namespace="default",
            image="nginx:alpine",
            status=ContainerStatus.RUNNING,
            runtime=RuntimeType.NORMAL,
            node="demo-node-1",
            ip="10.244.0.5",
            created_at=datetime.utcnow() - timedelta(hours=2),
            labels={"app": "nginx", "env": "demo"}
        ),
        ContainerInfo(
            id="container-002",
            name="app-sandboxed",
            namespace="default",
            image="myapp:latest",
            status=ContainerStatus.RUNNING,
            runtime=RuntimeType.SANDBOXED,
            node="demo-node-1",
            ip="10.244.0.6",
            created_at=datetime.utcnow() - timedelta(hours=1),
            labels={"app": "myapp", "env": "demo", "runtime": "kata"}
        )
    ]
    
    # Add deployed containers from store
    all_containers = demo_containers + demo_containers_store
    
    return ContainerListResponse(
        total=len(all_containers),
        containers=all_containers
    )


@app.get("/api/containers/{name}", response_model=ContainerInfo)
async def get_container(
    name: str,
    namespace: str = "default",
    current_user: UserResponse = Depends(require_viewer)
):
    """Get a specific container"""
    if not k8s_manager:
        raise HTTPException(status_code=503, detail="Kubernetes unavailable")
    
    try:
        container = k8s_manager.get_container(name=name, namespace=namespace)
        if not container:
            raise HTTPException(status_code=404, detail="Container not found")
        return container
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get container: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/containers/deploy", response_model=ContainerInfo)
async def deploy_container(
    deploy_req: ContainerDeployRequest
):
    """Deploy a new container - DEMO MODE (No Auth Required)"""
    from .models import ContainerStatus, RuntimeType
    import random
    
    # Create demo user for logging
    demo_user_email = "demo-user@platform.local"
    
    logger.info(
        f"Deploying container: {deploy_req.name} "
        f"(image={deploy_req.image}, runtime={deploy_req.runtime.value}) "
        f"in DEMO MODE"
    )
    
    # If Kubernetes is available, use it
    if k8s_manager:
        try:
            container = k8s_manager.deploy_container(deploy_req)
            
            # Broadcast to WebSocket clients
            await ws_manager.broadcast({
                "type": "container_deployed",
                "data": container.dict()
            })
            
            return container
        except Exception as e:
            logger.error(f"Failed to deploy container via K8s: {e}")
            # Fall through to demo mode
    
    # Demo mode - return mock container
    logger.info("Running in DEMO MODE - creating mock container")
    container = ContainerInfo(
        id=f"demo-{deploy_req.name}-{random.randint(1000, 9999)}",
        name=deploy_req.name,
        namespace=deploy_req.namespace or "default",
        image=deploy_req.image,
        status=ContainerStatus.RUNNING,
        runtime=RuntimeType.SANDBOXED if deploy_req.runtime == "kata" else RuntimeType.NORMAL,
        node="demo-node-1",
        ip=f"10.244.0.{random.randint(10, 250)}",
        created_at=datetime.utcnow(),
        labels=deploy_req.labels or {"app": deploy_req.name, "deployed-by": demo_user_email}
    )
    
    # Add to demo store
    demo_containers_store.append(container)
    
    # Broadcast to WebSocket clients
    await ws_manager.broadcast({
        "type": "container_deployed",
        "data": container.dict()
    })
    
    logger.info(f"Demo container created: {container.name} (ID: {container.id})")
    return container


@app.delete("/api/containers/{name}")
async def delete_container(
    name: str,
    namespace: str = "default"
):
    """Delete a container - DEMO MODE (No Auth Required)"""
    if not k8s_manager:
        # Demo mode - just return success
        logger.info(f"DEMO MODE: Simulating deletion of container {name}")
        return {"success": True, "message": f"Container {name} deleted (demo)"}
    
    try:
        logger.info(
            f"Deleting container: {name} in namespace {namespace}"
        )
        
        success = k8s_manager.delete_container(name=name, namespace=namespace)
        
        # Broadcast to WebSocket clients
        await ws_manager.broadcast({
            "type": "container_deleted",
            "data": {"name": name, "namespace": namespace}
        })
        
        return {"success": success, "message": f"Container {name} deleted"}
    except Exception as e:
        logger.error(f"Failed to delete container: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/containers/{name}/isolate")
async def isolate_container(
    name: str,
    isolate_req: IsolateContainerRequest
):
    """Isolate a container by applying network restrictions - DEMO MODE (No Auth Required)"""
    if not k8s_manager:
        # Demo mode - just return success
        logger.warning(f"DEMO MODE: Simulating isolation of container {name}")
        return {"success": True, "message": f"Container {name} isolated (demo)"}
    
    try:
        namespace = isolate_req.container_id.split("/")[0] if "/" in isolate_req.container_id else "default"
        
        logger.warning(
            f"Isolating container: {name} in namespace {namespace}. Reason: {isolate_req.reason}"
        )
        
        success = k8s_manager.isolate_container(name=name, namespace=namespace)
        
        # Broadcast to WebSocket clients
        await ws_manager.broadcast({
            "type": "container_isolated",
            "data": {"name": name, "namespace": namespace, "reason": isolate_req.reason}
        })
        
        return {"success": success, "message": f"Container {name} isolated"}
    except Exception as e:
        logger.error(f"Failed to isolate container: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# SECURITY ALERTS ENDPOINTS
# ============================================================================

@app.get("/api/alerts", response_model=AlertListResponse)
async def get_alerts(limit: int = 100, severity: ThreatSeverity = None):
    """Get security alerts from Falco - DEMO MODE"""
    try:
        alerts = await falco_client.get_alerts(limit=limit, severity=severity)
        return AlertListResponse(
            total=len(alerts),
            alerts=alerts
        )
    except Exception as e:
        logger.error(f"Failed to get alerts: {e}")
        # Return empty list on error
        return AlertListResponse(total=0, alerts=[])


@app.post("/api/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str):
    """Acknowledge a security alert - DEMO MODE (No Auth Required)"""
    try:
        demo_user_email = "demo-user@platform.local"
        success = falco_client.acknowledge_alert(alert_id, demo_user_email)
        if not success:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        return {"success": True, "message": f"Alert {alert_id} acknowledged"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to acknowledge alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/api/alerts/realtime")
async def realtime_alerts(websocket: WebSocket):
    """WebSocket endpoint for real-time security alerts"""
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


# ============================================================================
# SYSTEM STATUS ENDPOINTS
# ============================================================================

@app.get("/api/status", response_model=PlatformStatus)
async def get_platform_status():
    """Get platform health status and metrics - DEMO MODE (no auth required)"""
    try:
        # Demo mode - return mock data
        metrics = SystemMetrics(
            total_containers=3,
            running_containers=2,
            sandboxed_containers=1,
            normal_containers=2,
            total_alerts_24h=5,
            critical_alerts_24h=1,
            threats_blocked=2,
            cluster_health="healthy"
        )
        
        return PlatformStatus(
            status="healthy",
            kubernetes_connected=False,  # Demo mode
            falco_connected=False,  # Demo mode
            metrics=metrics,
            timestamp=datetime.utcnow()
        )
    except Exception as e:
        logger.error(f"Failed to get platform status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/metrics")
async def get_metrics(current_user: UserResponse = Depends(require_viewer)):
    """Get detailed platform metrics"""
    try:
        alert_stats = falco_client.get_alert_statistics()
        response_stats = threat_handler.get_response_statistics() if threat_handler else {}
        
        return {
            "alerts": alert_stats,
            "responses": response_stats,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Failed to get metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# DEMO/TESTING ENDPOINTS
# ============================================================================

@app.post("/api/demo/create-alert")
async def create_demo_alert(
    rule: str = "Demo Rule",
    severity: ThreatSeverity = ThreatSeverity.WARNING,
    current_user: UserResponse = Depends(require_admin)
):
    """Create a demo security alert for testing"""
    alert = falco_client.create_sample_alert(
        rule=rule,
        message=f"Demo alert: {rule}",
        severity=severity,
        container_name="demo-container",
        namespace="default"
    )
    
    # Trigger automated response
    if threat_handler:
        response = await threat_handler.handle_alert(alert)
    
    # Broadcast to WebSocket clients
    await ws_manager.broadcast({
        "type": "new_alert",
        "data": alert.dict()
    })
    
    return {"alert": alert, "message": "Demo alert created"}


# ============================================================================
# ROOT ENDPOINT
# ============================================================================

@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "name": "Hardened Container Platform API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }


# Background task to monitor alerts
@app.on_event("startup")
async def startup_event():
    """Initialize background tasks on startup"""
    logger.info("Starting Hardened Container Platform API")
    
    # Create some demo alerts for testing
    if falco_client:
        falco_client.create_sample_alert(
            rule="Shell Spawned in Container",
            message="Shell execution detected in container demo-nginx",
            severity=ThreatSeverity.WARNING,
            container_name="demo-nginx",
            namespace="default"
        )
        logger.info("Created demo alerts")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Hardened Container Platform API")
