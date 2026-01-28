import logging
from datetime import datetime
from typing import Optional
from .models import FalcoAlert, ThreatSeverity, ThreatResponse
from .k8s_manager import KubernetesManager
from .falco_client import FalcoClient

logger = logging.getLogger(__name__)


class ThreatHandler:
    """Handles automated responses to security threats"""
    
    def __init__(self, k8s_manager: KubernetesManager, falco_client: FalcoClient):
        """
        Initialize threat handler
        
        Args:
            k8s_manager: Kubernetes manager instance
            falco_client: Falco client instance
        """
        self.k8s_manager = k8s_manager
        self.falco_client = falco_client
        self.response_history: list[ThreatResponse] = []
        
        # Define response policies
        self.response_policies = {
            ThreatSeverity.CRITICAL: "kill",  # Kill container immediately
            ThreatSeverity.WARNING: "isolate",  # Isolate container
            ThreatSeverity.INFO: "log"  # Just log
        }
    
    async def handle_alert(self, alert: FalcoAlert) -> Optional[ThreatResponse]:
        """
        Handle a security alert with automated response
        
        Args:
            alert: Security alert from Falco
            
        Returns:
            ThreatResponse object if action was taken
        """
        try:
            # Determine action based on severity
            action = self.response_policies.get(alert.severity, "log")
            
            logger.info(
                f"Processing alert {alert.id}: {alert.rule} "
                f"(severity={alert.severity.value}, action={action})"
            )
            
            # Execute response action
            response = None
            
            if action == "kill" and alert.container_name:
                response = await self._kill_container(alert)
            elif action == "isolate" and alert.container_name:
                response = await self._isolate_container(alert)
            elif action == "log":
                response = await self._log_alert(alert)
            
            # Mark alert as having auto-response triggered
            if response and response.success:
                alert.auto_response_triggered = True
            
            # Store response in history
            if response:
                self.response_history.append(response)
                # Keep only last 1000 responses
                if len(self.response_history) > 1000:
                    self.response_history = self.response_history[-1000:]
            
            return response
            
        except Exception as e:
            logger.error(f"Failed to handle alert {alert.id}: {e}")
            return ThreatResponse(
                alert_id=alert.id,
                action="error",
                container_id=alert.container_id or "unknown",
                timestamp=datetime.utcnow(),
                success=False,
                details=str(e)
            )
    
    async def _kill_container(self, alert: FalcoAlert) -> ThreatResponse:
        """
        Kill a container in response to critical threat
        
        Args:
            alert: Security alert
            
        Returns:
            ThreatResponse object
        """
        try:
            namespace = alert.namespace or "default"
            container_name = alert.container_name
            
            logger.warning(
                f"CRITICAL THREAT: Killing container {container_name} "
                f"in namespace {namespace} due to: {alert.rule}"
            )
            
            # Delete the pod
            success = self.k8s_manager.delete_container(
                name=container_name,
                namespace=namespace
            )
            
            return ThreatResponse(
                alert_id=alert.id,
                action="kill",
                container_id=alert.container_id or container_name,
                timestamp=datetime.utcnow(),
                success=success,
                details=f"Container terminated due to critical threat: {alert.rule}"
            )
            
        except Exception as e:
            logger.error(f"Failed to kill container: {e}")
            return ThreatResponse(
                alert_id=alert.id,
                action="kill",
                container_id=alert.container_id or "unknown",
                timestamp=datetime.utcnow(),
                success=False,
                details=f"Failed to kill container: {str(e)}"
            )
    
    async def _isolate_container(self, alert: FalcoAlert) -> ThreatResponse:
        """
        Isolate a container by applying network restrictions
        
        Args:
            alert: Security alert
            
        Returns:
            ThreatResponse object
        """
        try:
            namespace = alert.namespace or "default"
            container_name = alert.container_name
            
            logger.warning(
                f"WARNING THREAT: Isolating container {container_name} "
                f"in namespace {namespace} due to: {alert.rule}"
            )
            
            # Apply network isolation
            success = self.k8s_manager.isolate_container(
                name=container_name,
                namespace=namespace
            )
            
            return ThreatResponse(
                alert_id=alert.id,
                action="isolate",
                container_id=alert.container_id or container_name,
                timestamp=datetime.utcnow(),
                success=success,
                details=f"Container isolated due to threat: {alert.rule}"
            )
            
        except Exception as e:
            logger.error(f"Failed to isolate container: {e}")
            return ThreatResponse(
                alert_id=alert.id,
                action="isolate",
                container_id=alert.container_id or "unknown",
                timestamp=datetime.utcnow(),
                success=False,
                details=f"Failed to isolate container: {str(e)}"
            )
    
    async def _log_alert(self, alert: FalcoAlert) -> ThreatResponse:
        """
        Log an alert without taking action
        
        Args:
            alert: Security alert
            
        Returns:
            ThreatResponse object
        """
        logger.info(
            f"INFO ALERT: {alert.rule} - {alert.message} "
            f"(container={alert.container_name})"
        )
        
        return ThreatResponse(
            alert_id=alert.id,
            action="log",
            container_id=alert.container_id or "unknown",
            timestamp=datetime.utcnow(),
            success=True,
            details=f"Alert logged: {alert.rule}"
        )
    
    def get_response_history(self, limit: int = 100) -> list[ThreatResponse]:
        """
        Get threat response history
        
        Args:
            limit: Maximum number of responses to return
            
        Returns:
            List of ThreatResponse objects
        """
        return self.response_history[-limit:]
    
    def get_response_statistics(self) -> dict:
        """Get statistics about threat responses"""
        total = len(self.response_history)
        killed = sum(1 for r in self.response_history if r.action == "kill" and r.success)
        isolated = sum(1 for r in self.response_history if r.action == "isolate" and r.success)
        logged = sum(1 for r in self.response_history if r.action == "log")
        failed = sum(1 for r in self.response_history if not r.success)
        
        return {
            "total_responses": total,
            "containers_killed": killed,
            "containers_isolated": isolated,
            "alerts_logged": logged,
            "failed_responses": failed
        }
    
    def update_response_policy(
        self,
        severity: ThreatSeverity,
        action: str
    ) -> bool:
        """
        Update the response policy for a severity level
        
        Args:
            severity: Threat severity level
            action: Action to take ("kill", "isolate", "log")
            
        Returns:
            True if successful
        """
        if action not in ["kill", "isolate", "log"]:
            logger.error(f"Invalid action: {action}")
            return False
        
        self.response_policies[severity] = action
        logger.info(f"Updated response policy: {severity.value} -> {action}")
        return True
