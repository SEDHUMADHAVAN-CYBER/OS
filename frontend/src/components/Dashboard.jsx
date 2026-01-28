import { useState, useEffect } from 'react';
import {
    Container, Shield, AlertTriangle, Activity,
    Box, Lock, TrendingUp, RefreshCw
} from 'lucide-react';
import { systemAPI, containersAPI, alertsAPI } from '../api';
import ContainerList from './ContainerList';
import SecurityAlerts from './SecurityAlerts';
import DeployWorkload from './DeployWorkload';

export default function Dashboard() {
    const [status, setStatus] = useState(null);
    const [containers, setContainers] = useState([]);
    const [alerts, setAlerts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showDeploy, setShowDeploy] = useState(false);
    const [refreshing, setRefreshing] = useState(false);

    const user = JSON.parse(localStorage.getItem('user') || '{}');

    useEffect(() => {
        fetchData();
        const interval = setInterval(fetchData, 10000); // Refresh every 10s
        return () => clearInterval(interval);
    }, []);

    const fetchData = async () => {
        try {
            const [statusRes, containersRes, alertsRes] = await Promise.all([
                systemAPI.getStatus(),
                containersAPI.list(),
                alertsAPI.list(50)
            ]);

            setStatus(statusRes.data);
            setContainers(containersRes.data.containers);
            setAlerts(alertsRes.data.alerts);
        } catch (error) {
            console.error('Failed to fetch data:', error);
        } finally {
            setLoading(false);
            setRefreshing(false);
        }
    };

    const handleRefresh = () => {
        setRefreshing(true);
        fetchData();
    };

    const handleDeploySuccess = () => {
        setShowDeploy(false);
        fetchData();
    };

    if (loading) {
        return (
            <div className="loading-container">
                <div className="loading-spinner"></div>
                <p>Loading platform data...</p>
            </div>
        );
    }

    const metrics = status?.metrics || {};
    const criticalAlerts = alerts.filter(a => a.severity === 'critical').length;

    return (
        <div className="dashboard">
            {/* Header */}
            <div className="page-header flex justify-between items-center">
                <div>
                    <h1 className="page-title">Security Dashboard</h1>
                    <p className="page-subtitle">
                        Welcome back, {user.name} ({user.role})
                    </p>
                </div>
                <div className="flex gap-md">
                    <button
                        className="btn btn-secondary"
                        onClick={handleRefresh}
                        disabled={refreshing}
                    >
                        <RefreshCw size={18} className={refreshing ? 'spinning' : ''} />
                        Refresh
                    </button>
                    {(user.role === 'admin' || user.role === 'operator') && (
                        <button
                            className="btn btn-primary"
                            onClick={() => setShowDeploy(true)}
                        >
                            <Box size={18} />
                            Deploy Workload
                        </button>
                    )}
                </div>
            </div>

            {/* Metrics Grid */}
            <div className="grid grid-cols-4 mb-xl">
                <div className="stat-card">
                    <div className="stat-icon" style={{ background: 'var(--gradient-primary)' }}>
                        <Container size={24} />
                    </div>
                    <div className="stat-label">Total Containers</div>
                    <div className="stat-value">{metrics.total_containers || 0}</div>
                    <div className="stat-change positive">
                        <TrendingUp size={16} />
                        {metrics.running_containers || 0} running
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon" style={{ background: 'var(--gradient-success)' }}>
                        <Shield size={24} />
                    </div>
                    <div className="stat-label">Sandboxed (Kata)</div>
                    <div className="stat-value">{metrics.sandboxed_containers || 0}</div>
                    <div className="stat-change">
                        <Lock size={16} />
                        Hardware isolated
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon" style={{ background: 'var(--gradient-warning)' }}>
                        <AlertTriangle size={24} />
                    </div>
                    <div className="stat-label">Alerts (24h)</div>
                    <div className="stat-value">{metrics.total_alerts_24h || 0}</div>
                    <div className={`stat-change ${criticalAlerts > 0 ? 'negative' : ''}`}>
                        {criticalAlerts} critical
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon" style={{ background: 'var(--gradient-danger)' }}>
                        <Activity size={24} />
                    </div>
                    <div className="stat-label">Threats Blocked</div>
                    <div className="stat-value">{metrics.threats_blocked || 0}</div>
                    <div className="stat-change positive">
                        Auto-response active
                    </div>
                </div>
            </div>

            {/* System Status */}
            <div className="card mb-xl">
                <div className="card-header">
                    <h3 className="card-title">Platform Status</h3>
                    <div className="flex gap-md">
                        <div className="status-indicator">
                            <span className={`status-dot ${status?.kubernetes_connected ? 'success' : 'danger'}`}></span>
                            Kubernetes
                        </div>
                        <div className="status-indicator">
                            <span className={`status-dot ${status?.falco_connected ? 'success' : 'danger'}`}></span>
                            Falco
                        </div>
                    </div>
                </div>
            </div>

            {/* Main Content Grid */}
            <div className="grid grid-cols-2 gap-xl">
                <div className="card">
                    <div className="card-header">
                        <h3 className="card-title">Running Containers</h3>
                        <span className="badge badge-primary">{containers.length}</span>
                    </div>
                    <div className="card-body">
                        <ContainerList containers={containers} onUpdate={fetchData} />
                    </div>
                </div>

                <div className="card">
                    <div className="card-header">
                        <h3 className="card-title">Security Alerts</h3>
                        <span className={`badge ${criticalAlerts > 0 ? 'badge-critical' : 'badge-success'}`}>
                            {alerts.length} total
                        </span>
                    </div>
                    <div className="card-body">
                        <SecurityAlerts alerts={alerts} onUpdate={fetchData} />
                    </div>
                </div>
            </div>

            {/* Deploy Modal */}
            {showDeploy && (
                <DeployWorkload
                    onClose={() => setShowDeploy(false)}
                    onSuccess={handleDeploySuccess}
                />
            )}

            <style jsx>{`
        .loading-container {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          min-height: 60vh;
          gap: var(--spacing-lg);
        }

        .loading-spinner {
          width: 48px;
          height: 48px;
          border: 4px solid var(--color-border);
          border-top-color: var(--color-primary);
          border-radius: 50%;
          animation: spin 1s linear infinite;
        }

        @keyframes spin {
          to { transform: rotate(360deg); }
        }

        .spinning {
          animation: spin 1s linear infinite;
        }

        .stat-icon {
          width: 48px;
          height: 48px;
          border-radius: var(--radius-lg);
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
          margin-bottom: var(--spacing-md);
        }

        .status-indicator {
          display: flex;
          align-items: center;
          gap: var(--spacing-xs);
          font-size: var(--font-size-sm);
          color: var(--color-text-secondary);
        }

        .status-dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          animation: pulse 2s infinite;
        }

        .status-dot.success {
          background: var(--color-success);
        }

        .status-dot.danger {
          background: var(--color-danger);
        }
      `}</style>
        </div>
    );
}
