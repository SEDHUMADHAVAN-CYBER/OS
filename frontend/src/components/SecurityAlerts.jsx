import { AlertTriangle, CheckCircle, Info } from 'lucide-react';
import { alertsAPI } from '../api';

export default function SecurityAlerts({ alerts, onUpdate }) {
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    const canAcknowledge = user.role === 'admin' || user.role === 'operator';

    const handleAcknowledge = async (alertId) => {
        try {
            await alertsAPI.acknowledge(alertId);
            onUpdate();
        } catch (error) {
            alert('Failed to acknowledge alert');
        }
    };

    const getSeverityIcon = (severity) => {
        switch (severity) {
            case 'critical': return <AlertTriangle size={16} />;
            case 'warning': return <AlertTriangle size={16} />;
            default: return <Info size={16} />;
        }
    };

    if (alerts.length === 0) {
        return (
            <div className="text-center" style={{ padding: 'var(--spacing-xl)' }}>
                <CheckCircle size={48} style={{ color: 'var(--color-success)', margin: '0 auto var(--spacing-md)' }} />
                <p style={{ color: 'var(--color-text-tertiary)' }}>No security alerts</p>
            </div>
        );
    }

    return (
        <div className="alerts-list">
            {alerts.slice(0, 10).map((alert) => (
                <div key={alert.id} className={`alert-item severity-${alert.severity}`}>
                    <div className="alert-header">
                        <span className={`badge badge-${alert.severity}`}>
                            {getSeverityIcon(alert.severity)}
                            {alert.severity}
                        </span>
                        <span className="alert-time">
                            {new Date(alert.timestamp).toLocaleTimeString()}
                        </span>
                    </div>
                    <h5 className="alert-rule">{alert.rule}</h5>
                    <p className="alert-message">{alert.message}</p>
                    {alert.container_name && (
                        <p className="alert-container">Container: {alert.container_name}</p>
                    )}
                    {canAcknowledge && !alert.acknowledged && (
                        <button
                            className="btn btn-sm btn-secondary"
                            onClick={() => handleAcknowledge(alert.id)}
                        >
                            Acknowledge
                        </button>
                    )}
                    {alert.acknowledged && (
                        <span className="badge badge-success">Acknowledged</span>
                    )}
                </div>
            ))}
            <style jsx>{`
        .alerts-list {
          display: flex;
          flex-direction: column;
          gap: var(--spacing-md);
          max-height: 400px;
          overflow-y: auto;
        }
        .alert-item {
          padding: var(--spacing-md);
          border-left: 4px solid;
          border-radius: var(--radius-md);
          background: var(--color-bg-tertiary);
        }
        .alert-item.severity-critical {
          border-color: var(--color-critical);
          background: rgba(220, 38, 38, 0.05);
        }
        .alert-item.severity-warning {
          border-color: var(--color-warning);
          background: rgba(245, 158, 11, 0.05);
        }
        .alert-item.severity-info {
          border-color: var(--color-accent);
          background: rgba(6, 182, 212, 0.05);
        }
        .alert-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: var(--spacing-sm);
        }
        .alert-time {
          font-size: var(--font-size-xs);
          color: var(--color-text-muted);
        }
        .alert-rule {
          margin: 0 0 var(--spacing-xs) 0;
          font-size: var(--font-size-base);
          font-weight: 600;
          color: var(--color-text-primary);
        }
        .alert-message {
          margin: 0 0 var(--spacing-xs) 0;
          font-size: var(--font-size-sm);
          color: var(--color-text-secondary);
        }
        .alert-container {
          margin: 0;
          font-size: var(--font-size-xs);
          color: var(--color-text-muted);
        }
      `}</style>
        </div>
    );
}
