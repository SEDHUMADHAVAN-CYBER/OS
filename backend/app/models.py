from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class RuntimeType(str, Enum):
    """Container runtime types"""
    NORMAL = "normal"
    SANDBOXED = "kata"


class ContainerStatus(str, Enum):
    """Container lifecycle status"""
    PENDING = "Pending"
    RUNNING = "Running"
    SUCCEEDED = "Succeeded"
    FAILED = "Failed"
    UNKNOWN = "Unknown"
    TERMINATED = "Terminated"
    ISOLATED = "Isolated"


class ThreatSeverity(str, Enum):
    """Security alert severity levels"""
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


class UserRole(str, Enum):
    """User access roles"""
    ADMIN = "admin"
    OPERATOR = "operator"
    VIEWER = "viewer"


# Authentication Models
class UserLogin(BaseModel):
    """User login request"""
    email: str
    password: str


class UserResponse(BaseModel):
    """User information response"""
    id: str
    email: str
    role: UserRole
    name: str


class Token(BaseModel):
    """JWT token response"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# Container Models
class ContainerDeployRequest(BaseModel):
    """Request to deploy a new container"""
    name: str = Field(..., description="Container name")
    image: str = Field(..., description="Container image (e.g., nginx:latest)")
    runtime: RuntimeType = Field(default=RuntimeType.NORMAL, description="Runtime type")
    namespace: str = Field(default="default", description="Kubernetes namespace")
    replicas: int = Field(default=1, ge=1, le=10, description="Number of replicas")
    env_vars: Optional[Dict[str, str]] = Field(default=None, description="Environment variables")
    labels: Optional[Dict[str, str]] = Field(default=None, description="Pod labels")
    resource_limits: Optional[Dict[str, str]] = Field(
        default=None,
        description="Resource limits (cpu, memory)"
    )


class ContainerInfo(BaseModel):
    """Container information"""
    id: str
    name: str
    namespace: str
    image: str
    status: ContainerStatus
    runtime: RuntimeType
    node: Optional[str] = None
    ip: Optional[str] = None
    created_at: datetime
    labels: Dict[str, str] = {}
    resource_usage: Optional[Dict[str, Any]] = None


class ContainerListResponse(BaseModel):
    """List of containers"""
    total: int
    containers: List[ContainerInfo]


# Security Alert Models
class FalcoAlert(BaseModel):
    """Falco security alert"""
    id: str
    timestamp: datetime
    severity: ThreatSeverity
    rule: str
    message: str
    container_id: Optional[str] = None
    container_name: Optional[str] = None
    namespace: Optional[str] = None
    pod_name: Optional[str] = None
    source: str = "falco"
    output_fields: Dict[str, Any] = {}
    acknowledged: bool = False
    auto_response_triggered: bool = False


class AlertListResponse(BaseModel):
    """List of security alerts"""
    total: int
    alerts: List[FalcoAlert]


class AlertAcknowledge(BaseModel):
    """Acknowledge an alert"""
    alert_id: str
    acknowledged_by: str
    notes: Optional[str] = None


# System Status Models
class SystemMetrics(BaseModel):
    """Platform metrics"""
    total_containers: int
    running_containers: int
    sandboxed_containers: int
    normal_containers: int
    total_alerts_24h: int
    critical_alerts_24h: int
    threats_blocked: int
    cluster_health: str


class PlatformStatus(BaseModel):
    """Overall platform status"""
    status: str
    kubernetes_connected: bool
    falco_connected: bool
    metrics: SystemMetrics
    timestamp: datetime


# Threat Response Models
class ThreatResponse(BaseModel):
    """Automated threat response action"""
    alert_id: str
    action: str  # "kill", "isolate", "log"
    container_id: str
    timestamp: datetime
    success: bool
    details: Optional[str] = None


class IsolateContainerRequest(BaseModel):
    """Request to isolate a container"""
    container_id: str
    reason: str
    duration_minutes: Optional[int] = None


# Error Response
class ErrorResponse(BaseModel):
    """Error response"""
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
