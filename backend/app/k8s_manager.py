from kubernetes import client, config
from kubernetes.client.rest import ApiException
from typing import List, Optional, Dict, Any
from datetime import datetime
import os
import logging
from .models import (
    ContainerDeployRequest,
    ContainerInfo,
    ContainerStatus,
    RuntimeType
)

logger = logging.getLogger(__name__)


class KubernetesManager:
    """Manages Kubernetes operations for container deployment and management"""
    
    def __init__(self):
        """Initialize Kubernetes client"""
        try:
            # Try to load in-cluster config first
            config.load_incluster_config()
            logger.info("Loaded in-cluster Kubernetes configuration")
        except config.ConfigException:
            try:
                # Fall back to kubeconfig file
                config.load_kube_config()
                logger.info("Loaded Kubernetes configuration from kubeconfig")
            except config.ConfigException as e:
                logger.error(f"Could not load Kubernetes configuration: {e}")
                raise
        
        self.core_v1 = client.CoreV1Api()
        self.apps_v1 = client.AppsV1Api()
        
    def deploy_container(self, deploy_req: ContainerDeployRequest) -> ContainerInfo:
        """Deploy a new container/pod to Kubernetes"""
        try:
            # Create pod specification
            container = client.V1Container(
                name=deploy_req.name,
                image=deploy_req.image,
                env=[
                    client.V1EnvVar(name=k, value=v)
                    for k, v in (deploy_req.env_vars or {}).items()
                ],
            )
            
            # Add resource limits if specified
            if deploy_req.resource_limits:
                container.resources = client.V1ResourceRequirements(
                    limits=deploy_req.resource_limits,
                    requests=deploy_req.resource_limits
                )
            
            # Create pod spec with security context
            pod_spec = client.V1PodSpec(
                containers=[container],
                security_context=client.V1PodSecurityContext(
                    run_as_non_root=True,
                    run_as_user=1000,
                    fs_group=1000,
                ),
            )
            
            # Add runtime class for sandboxed containers
            if deploy_req.runtime == RuntimeType.SANDBOXED:
                pod_spec.runtime_class_name = "kata"
            
            # Create labels
            labels = deploy_req.labels or {}
            labels.update({
                "app": deploy_req.name,
                "managed-by": "hardened-platform",
                "runtime": deploy_req.runtime.value
            })
            
            # Create pod metadata
            metadata = client.V1ObjectMeta(
                name=deploy_req.name,
                namespace=deploy_req.namespace,
                labels=labels,
                annotations={
                    "deployed-at": datetime.utcnow().isoformat(),
                    "runtime-type": deploy_req.runtime.value
                }
            )
            
            # Create pod
            pod = client.V1Pod(
                api_version="v1",
                kind="Pod",
                metadata=metadata,
                spec=pod_spec
            )
            
            # Deploy to Kubernetes
            created_pod = self.core_v1.create_namespaced_pod(
                namespace=deploy_req.namespace,
                body=pod
            )
            
            logger.info(f"Deployed pod {deploy_req.name} in namespace {deploy_req.namespace}")
            
            return self._pod_to_container_info(created_pod)
            
        except ApiException as e:
            logger.error(f"Failed to deploy container: {e}")
            raise Exception(f"Kubernetes API error: {e.reason}")
    
    def list_containers(self, namespace: Optional[str] = None) -> List[ContainerInfo]:
        """List all containers/pods"""
        try:
            if namespace:
                pods = self.core_v1.list_namespaced_pod(namespace=namespace)
            else:
                pods = self.core_v1.list_pod_for_all_namespaces()
            
            containers = []
            for pod in pods.items:
                # Filter only pods managed by our platform
                if pod.metadata.labels and pod.metadata.labels.get("managed-by") == "hardened-platform":
                    containers.append(self._pod_to_container_info(pod))
            
            return containers
            
        except ApiException as e:
            logger.error(f"Failed to list containers: {e}")
            raise Exception(f"Kubernetes API error: {e.reason}")
    
    def get_container(self, name: str, namespace: str = "default") -> Optional[ContainerInfo]:
        """Get a specific container by name"""
        try:
            pod = self.core_v1.read_namespaced_pod(name=name, namespace=namespace)
            return self._pod_to_container_info(pod)
        except ApiException as e:
            if e.status == 404:
                return None
            logger.error(f"Failed to get container: {e}")
            raise Exception(f"Kubernetes API error: {e.reason}")
    
    def delete_container(self, name: str, namespace: str = "default") -> bool:
        """Delete a container/pod"""
        try:
            self.core_v1.delete_namespaced_pod(
                name=name,
                namespace=namespace,
                body=client.V1DeleteOptions(
                    grace_period_seconds=0,
                    propagation_policy='Foreground'
                )
            )
            logger.info(f"Deleted pod {name} in namespace {namespace}")
            return True
        except ApiException as e:
            logger.error(f"Failed to delete container: {e}")
            raise Exception(f"Kubernetes API error: {e.reason}")
    
    def isolate_container(self, name: str, namespace: str = "default") -> bool:
        """Isolate a container by applying network policy"""
        try:
            # Create a deny-all network policy for this pod
            network_policy = client.V1NetworkPolicy(
                api_version="networking.k8s.io/v1",
                kind="NetworkPolicy",
                metadata=client.V1ObjectMeta(
                    name=f"isolate-{name}",
                    namespace=namespace
                ),
                spec=client.V1NetworkPolicySpec(
                    pod_selector=client.V1LabelSelector(
                        match_labels={"app": name}
                    ),
                    policy_types=["Ingress", "Egress"],
                    # Empty ingress/egress = deny all
                    ingress=[],
                    egress=[]
                )
            )
            
            networking_v1 = client.NetworkingV1Api()
            networking_v1.create_namespaced_network_policy(
                namespace=namespace,
                body=network_policy
            )
            
            # Update pod labels to mark as isolated
            pod = self.core_v1.read_namespaced_pod(name=name, namespace=namespace)
            pod.metadata.labels["security-status"] = "isolated"
            self.core_v1.patch_namespaced_pod(name=name, namespace=namespace, body=pod)
            
            logger.info(f"Isolated pod {name} in namespace {namespace}")
            return True
            
        except ApiException as e:
            logger.error(f"Failed to isolate container: {e}")
            raise Exception(f"Kubernetes API error: {e.reason}")
    
    def get_cluster_health(self) -> Dict[str, Any]:
        """Get Kubernetes cluster health status"""
        try:
            # Get node status
            nodes = self.core_v1.list_node()
            node_status = {
                "total": len(nodes.items),
                "ready": sum(1 for node in nodes.items if self._is_node_ready(node))
            }
            
            # Get pod statistics
            pods = self.core_v1.list_pod_for_all_namespaces()
            pod_status = {
                "total": len(pods.items),
                "running": sum(1 for pod in pods.items if pod.status.phase == "Running"),
                "pending": sum(1 for pod in pods.items if pod.status.phase == "Pending"),
                "failed": sum(1 for pod in pods.items if pod.status.phase == "Failed")
            }
            
            return {
                "connected": True,
                "nodes": node_status,
                "pods": pod_status,
                "healthy": node_status["ready"] == node_status["total"]
            }
            
        except Exception as e:
            logger.error(f"Failed to get cluster health: {e}")
            return {
                "connected": False,
                "error": str(e)
            }
    
    def _pod_to_container_info(self, pod) -> ContainerInfo:
        """Convert Kubernetes Pod to ContainerInfo model"""
        # Determine runtime type from labels or runtime class
        runtime = RuntimeType.NORMAL
        if pod.spec.runtime_class_name == "kata":
            runtime = RuntimeType.SANDBOXED
        elif pod.metadata.labels and pod.metadata.labels.get("runtime") == "kata":
            runtime = RuntimeType.SANDBOXED
        
        # Map pod phase to container status
        status_map = {
            "Pending": ContainerStatus.PENDING,
            "Running": ContainerStatus.RUNNING,
            "Succeeded": ContainerStatus.SUCCEEDED,
            "Failed": ContainerStatus.FAILED,
            "Unknown": ContainerStatus.UNKNOWN
        }
        status = status_map.get(pod.status.phase, ContainerStatus.UNKNOWN)
        
        # Check if isolated
        if pod.metadata.labels and pod.metadata.labels.get("security-status") == "isolated":
            status = ContainerStatus.ISOLATED
        
        # Get container image
        image = pod.spec.containers[0].image if pod.spec.containers else "unknown"
        
        return ContainerInfo(
            id=pod.metadata.uid,
            name=pod.metadata.name,
            namespace=pod.metadata.namespace,
            image=image,
            status=status,
            runtime=runtime,
            node=pod.spec.node_name,
            ip=pod.status.pod_ip,
            created_at=pod.metadata.creation_timestamp,
            labels=pod.metadata.labels or {}
        )
    
    def _is_node_ready(self, node) -> bool:
        """Check if a node is ready"""
        if not node.status.conditions:
            return False
        for condition in node.status.conditions:
            if condition.type == "Ready":
                return condition.status == "True"
        return False
