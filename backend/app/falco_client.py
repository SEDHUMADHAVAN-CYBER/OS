import httpx
import json
import logging
from typing import List, Optional, AsyncIterator
from datetime import datetime
import asyncio
from .models import FalcoAlert, ThreatSeverity
import uuid

logger = logging.getLogger(__name__)


class FalcoClient:
    """Client for integrating with Falco runtime security"""
    
    def __init__(self, falco_endpoint: str = "http://localhost:8765"):
        """
        Initialize Falco client
        
        Args:
            falco_endpoint: Falco HTTP endpoint for alerts
        """
        self.falco_endpoint = falco_endpoint
        self.alerts_cache: List[FalcoAlert] = []
        self.max_cache_size = 1000
        
    async def get_alerts(
        self,
        limit: int = 100,
        severity: Optional[ThreatSeverity] = None
    ) -> List[FalcoAlert]:
        """
        Get security alerts from Falco
        
        Args:
            limit: Maximum number of alerts to return
            severity: Filter by severity level
            
        Returns:
            List of FalcoAlert objects
        """
        try:
            # In production, this would query Falco's HTTP endpoint or read from a log file
            # For now, we'll return cached alerts
            alerts = self.alerts_cache.copy()
            
            # Filter by severity if specified
            if severity:
                alerts = [a for a in alerts if a.severity == severity]
            
            # Sort by timestamp (newest first)
            alerts.sort(key=lambda x: x.timestamp, reverse=True)
            
            return alerts[:limit]
            
        except Exception as e:
            logger.error(f"Failed to get Falco alerts: {e}")
            return []
    
    async def stream_alerts(self) -> AsyncIterator[FalcoAlert]:
        """
        Stream real-time alerts from Falco
        
        Yields:
            FalcoAlert objects as they occur
        """
        # In production, this would connect to Falco's gRPC stream or tail logs
        # For demo purposes, we'll simulate streaming
        while True:
            try:
                # Check for new alerts (in production, this would be event-driven)
                await asyncio.sleep(2)
                
                # Simulate receiving alerts (replace with actual Falco integration)
                # This is where you'd parse Falco JSON output
                
            except Exception as e:
                logger.error(f"Error streaming Falco alerts: {e}")
                await asyncio.sleep(5)
    
    def parse_falco_event(self, event_json: str) -> Optional[FalcoAlert]:
        """
        Parse a Falco event from JSON
        
        Args:
            event_json: JSON string from Falco
            
        Returns:
            FalcoAlert object or None if parsing fails
        """
        try:
            event = json.loads(event_json)
            
            # Map Falco priority to our severity
            priority_map = {
                "Emergency": ThreatSeverity.CRITICAL,
                "Alert": ThreatSeverity.CRITICAL,
                "Critical": ThreatSeverity.CRITICAL,
                "Error": ThreatSeverity.WARNING,
                "Warning": ThreatSeverity.WARNING,
                "Notice": ThreatSeverity.INFO,
                "Informational": ThreatSeverity.INFO,
                "Debug": ThreatSeverity.INFO
            }
            
            severity = priority_map.get(
                event.get("priority", "Warning"),
                ThreatSeverity.WARNING
            )
            
            # Extract container information
            output_fields = event.get("output_fields", {})
            
            alert = FalcoAlert(
                id=str(uuid.uuid4()),
                timestamp=datetime.fromisoformat(
                    event.get("time", datetime.utcnow().isoformat())
                ),
                severity=severity,
                rule=event.get("rule", "Unknown Rule"),
                message=event.get("output", ""),
                container_id=output_fields.get("container.id"),
                container_name=output_fields.get("container.name"),
                namespace=output_fields.get("k8s.ns.name"),
                pod_name=output_fields.get("k8s.pod.name"),
                output_fields=output_fields,
                acknowledged=False,
                auto_response_triggered=False
            )
            
            # Add to cache
            self.add_alert_to_cache(alert)
            
            return alert
            
        except Exception as e:
            logger.error(f"Failed to parse Falco event: {e}")
            return None
    
    def add_alert_to_cache(self, alert: FalcoAlert):
        """Add an alert to the cache"""
        self.alerts_cache.insert(0, alert)
        
        # Trim cache if too large
        if len(self.alerts_cache) > self.max_cache_size:
            self.alerts_cache = self.alerts_cache[:self.max_cache_size]
    
    def create_sample_alert(
        self,
        rule: str,
        message: str,
        severity: ThreatSeverity,
        container_name: Optional[str] = None,
        namespace: Optional[str] = None
    ) -> FalcoAlert:
        """
        Create a sample alert for testing/demo
        
        Args:
            rule: Rule name that triggered
            message: Alert message
            severity: Alert severity
            container_name: Container name
            namespace: Kubernetes namespace
            
        Returns:
            FalcoAlert object
        """
        alert = FalcoAlert(
            id=str(uuid.uuid4()),
            timestamp=datetime.utcnow(),
            severity=severity,
            rule=rule,
            message=message,
            container_name=container_name,
            namespace=namespace,
            output_fields={
                "proc.name": "bash",
                "evt.type": "execve",
                "user.name": "root"
            },
            acknowledged=False,
            auto_response_triggered=False
        )
        
        self.add_alert_to_cache(alert)
        return alert
    
    async def check_falco_health(self) -> bool:
        """
        Check if Falco is running and accessible
        
        Returns:
            True if Falco is healthy, False otherwise
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.falco_endpoint}/healthz",
                    timeout=5.0
                )
                return response.status_code == 200
        except Exception as e:
            logger.warning(f"Falco health check failed: {e}")
            return False
    
    def acknowledge_alert(self, alert_id: str, acknowledged_by: str) -> bool:
        """
        Acknowledge an alert
        
        Args:
            alert_id: Alert ID to acknowledge
            acknowledged_by: User who acknowledged
            
        Returns:
            True if successful
        """
        for alert in self.alerts_cache:
            if alert.id == alert_id:
                alert.acknowledged = True
                logger.info(f"Alert {alert_id} acknowledged by {acknowledged_by}")
                return True
        return False
    
    def get_alert_statistics(self) -> dict:
        """Get statistics about alerts"""
        total = len(self.alerts_cache)
        critical = sum(1 for a in self.alerts_cache if a.severity == ThreatSeverity.CRITICAL)
        warning = sum(1 for a in self.alerts_cache if a.severity == ThreatSeverity.WARNING)
        info = sum(1 for a in self.alerts_cache if a.severity == ThreatSeverity.INFO)
        acknowledged = sum(1 for a in self.alerts_cache if a.acknowledged)
        auto_responded = sum(1 for a in self.alerts_cache if a.auto_response_triggered)
        
        # Get alerts from last 24 hours
        now = datetime.utcnow()
        last_24h = sum(
            1 for a in self.alerts_cache
            if (now - a.timestamp).total_seconds() < 86400
        )
        critical_24h = sum(
            1 for a in self.alerts_cache
            if a.severity == ThreatSeverity.CRITICAL
            and (now - a.timestamp).total_seconds() < 86400
        )
        
        return {
            "total": total,
            "critical": critical,
            "warning": warning,
            "info": info,
            "acknowledged": acknowledged,
            "auto_responded": auto_responded,
            "last_24h": last_24h,
            "critical_24h": critical_24h
        }


# Example Falco rules for reference
EXAMPLE_FALCO_RULES = """
# Detect privilege escalation
- rule: Privilege Escalation Detected
  desc: Detect attempts to escalate privileges
  condition: >
    spawned_process and
    (proc.name in (sudo, su, pkexec) or
     proc.args contains "chmod +s")
  output: >
    Privilege escalation attempt detected
    (user=%user.name command=%proc.cmdline container=%container.name)
  priority: CRITICAL

# Detect sensitive file access
- rule: Sensitive File Access
  desc: Detect access to sensitive files
  condition: >
    open_read and
    fd.name in (/etc/shadow, /etc/passwd, /etc/sudoers)
  output: >
    Sensitive file accessed
    (file=%fd.name user=%user.name container=%container.name)
  priority: WARNING

# Detect unexpected network connections
- rule: Unexpected Outbound Connection
  desc: Detect unexpected network connections
  condition: >
    outbound and
    not fd.sip in (allowed_ips)
  output: >
    Unexpected outbound connection
    (dest=%fd.rip port=%fd.rport container=%container.name)
  priority: WARNING

# Detect shell spawning in container
- rule: Shell Spawned in Container
  desc: Detect shell execution in container
  condition: >
    spawned_process and
    container and
    proc.name in (bash, sh, zsh, ksh)
  output: >
    Shell spawned in container
    (shell=%proc.name user=%user.name container=%container.name)
  priority: WARNING

# Detect binary execution from /tmp
- rule: Binary Execution from Tmp
  desc: Detect execution of binaries from /tmp
  condition: >
    spawned_process and
    proc.pname in (bash, sh) and
    fd.name startswith /tmp
  output: >
    Binary executed from /tmp
    (binary=%proc.name path=%fd.name container=%container.name)
  priority: CRITICAL
"""
