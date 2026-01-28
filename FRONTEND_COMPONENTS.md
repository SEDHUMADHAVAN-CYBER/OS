# Remaining Frontend Components Code

## ContainerList.jsx
```jsx
import { Trash2, Shield, AlertOctagon } from 'lucide-react';
import { containersAPI } from '../api';

export default function ContainerList({ containers, onUpdate }) {
  const user = JSON.parse(localStorage.getItem('user') || '{}');
  const canManage = user.role === 'admin' || user.role === 'operator';

  const handleDelete = async (name, namespace) => {
    if (!confirm(`Delete container ${name}?`)) return;
    
    try {
      await containersAPI.delete(name, namespace);
      onUpdate();
    } catch (error) {
      alert('Failed to delete container');
    }
  };

  const handleIsolate = async (name, namespace) => {
    if (!confirm(`Isolate container ${name}?`)) return;
    
    try {
      await containersAPI.isolate(name, {
        container_id: `${namespace}/${name}`,
        reason: 'Manual isolation by operator'
      });
      onUpdate();
    } catch (error) {
      alert('Failed to isolate container');
    }
  };

  if (containers.length === 0) {
    return <p className="text-center" style={{color: 'var(--color-text-tertiary)'}}>No containers running</p>;
  }

  return (
    <div className="container-list">
      {containers.map((container) => (
        <div key={container.id} className="container-item">
          <div className="container-info">
            <div className="flex items-center gap-sm">
              <h4>{container.name}</h4>
              <span className={`badge badge-${container.status.toLowerCase() === 'running' ? 'success' : 'warning'}`}>
                {container.status}
              </span>
              {container.runtime === 'kata' && (
                <span className="badge badge-primary">
                  <Shield size={12} /> Sandboxed
                </span>
              )}
            </div>
            <p className="container-meta">
              {container.image} • {container.namespace}
            </p>
          </div>
          {canManage && (
            <div className="container-actions">
              <button
                className="btn btn-sm btn-warning"
                onClick={() => handleIsolate(container.name, container.namespace)}
                title="Isolate container"
              >
                <AlertOctagon size={16} />
              </button>
              <button
                className="btn btn-sm btn-danger"
                onClick={() => handleDelete(container.name, container.namespace)}
                title="Delete container"
              >
                <Trash2 size={16} />
              </button>
            </div>
          )}
        </div>
      ))}
      <style jsx>{\`
        .container-list {
          display: flex;
          flex-direction: column;
          gap: var(--spacing-md);
          max-height: 400px;
          overflow-y: auto;
        }
        .container-item {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: var(--spacing-md);
          background: var(--color-bg-tertiary);
          border: 1px solid var(--color-border);
          border-radius: var(--radius-md);
          transition: all var(--transition-base);
        }
        .container-item:hover {
          border-color: var(--color-border-light);
          transform: translateX(4px);
        }
        .container-info h4 {
          margin: 0;
          font-size: var(--font-size-base);
          color: var(--color-text-primary);
        }
        .container-meta {
          margin: 0;
          font-size: var(--font-size-sm);
          color: var(--color-text-muted);
        }
        .container-actions {
          display: flex;
          gap: var(--spacing-sm);
        }
      \`}</style>
    </div>
  );
}
```

## SecurityAlerts.jsx
```jsx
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
      <div className="text-center" style={{padding: 'var(--spacing-xl)'}}>
        <CheckCircle size={48} style={{color: 'var(--color-success)', margin: '0 auto var(--spacing-md)'}} />
        <p style={{color: 'var(--color-text-tertiary)'}}>No security alerts</p>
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
      <style jsx>{\`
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
      \`}</style>
    </div>
  );
}
```

## DeployWorkload.jsx
```jsx
import { useState } from 'react';
import { X, Box, Shield } from 'lucide-react';
import { containersAPI } from '../api';

export default function DeployWorkload({ onClose, onSuccess }) {
  const [formData, setFormData] = useState({
    name: '',
    image: 'nginx:alpine',
    runtime: 'normal',
    namespace: 'default',
    replicas: 1
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      await containersAPI.deploy(formData);
      onSuccess();
    } catch (error) {
      alert('Failed to deploy container: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>
            <Box size={24} />
            Deploy New Workload
          </h2>
          <button className="btn btn-ghost" onClick={onClose}>
            <X size={24} />
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">Container Name</label>
            <input
              type="text"
              className="form-input"
              value={formData.name}
              onChange={(e) => setFormData({...formData, name: e.target.value})}
              placeholder="my-container"
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Container Image</label>
            <input
              type="text"
              className="form-input"
              value={formData.image}
              onChange={(e) => setFormData({...formData, image: e.target.value})}
              placeholder="nginx:alpine"
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Runtime Type</label>
            <select
              className="form-select"
              value={formData.runtime}
              onChange={(e) => setFormData({...formData, runtime: e.target.value})}
            >
              <option value="normal">Normal (containerd)</option>
              <option value="kata">Sandboxed (Kata Containers)</option>
            </select>
            {formData.runtime === 'kata' && (
              <p style={{fontSize: 'var(--font-size-sm)', color: 'var(--color-text-muted)', marginTop: 'var(--spacing-xs)'}}>
                <Shield size={14} /> Hardware-level isolation with separate kernel
              </p>
            )}
          </div>

          <div className="form-group">
            <label className="form-label">Namespace</label>
            <input
              type="text"
              className="form-input"
              value={formData.namespace}
              onChange={(e) => setFormData({...formData, namespace: e.target.value})}
              placeholder="default"
            />
          </div>

          <div className="modal-footer">
            <button type="button" className="btn btn-secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Deploying...' : 'Deploy Container'}
            </button>
          </div>
        </form>

        <style jsx>{\`
          .modal-overlay {
            position: fixed;
            inset: 0;
            background: rgba(0, 0, 0, 0.7);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 1000;
            animation: fadeIn 0.2s;
          }
          .modal-content {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-xl);
            padding: var(--spacing-2xl);
            max-width: 600px;
            width: 90%;
            max-height: 90vh;
            overflow-y: auto;
            animation: slideIn 0.3s;
          }
          .modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: var(--spacing-xl);
          }
          .modal-header h2 {
            display: flex;
            align-items: center;
            gap: var(--spacing-sm);
            margin: 0;
          }
          .modal-footer {
            display: flex;
            justify-content: flex-end;
            gap: var(--spacing-md);
            margin-top: var(--spacing-xl);
          }
        \`}</style>
      </div>
    </div>
  );
}
```

## Navbar.jsx
```jsx
import { useNavigate } from 'react-router-dom';
import { Shield, LogOut, User } from 'lucide-react';
import { authAPI } from '../api';

export default function Navbar() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem('user') || '{}');

  const handleLogout = async () => {
    try {
      await authAPI.logout();
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      navigate('/login');
    }
  };

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <Shield size={32} />
        <span>Hardened Container Platform</span>
      </div>
      <div className="navbar-menu">
        <div className="navbar-user">
          <User size={20} />
          <span>{user.name}</span>
          <span className="badge badge-primary">{user.role}</span>
        </div>
        <button className="btn btn-ghost" onClick={handleLogout}>
          <LogOut size={20} />
          Logout
        </button>
      </div>
      <style jsx>{\`
        .navbar {
          background: var(--color-surface);
          border-bottom: 1px solid var(--color-border);
          padding: var(--spacing-lg) var(--spacing-xl);
          display: flex;
          justify-content: space-between;
          align-items: center;
        }
        .navbar-brand {
          display: flex;
          align-items: center;
          gap: var(--spacing-md);
          font-size: var(--font-size-xl);
          font-weight: 700;
          color: var(--color-text-primary);
        }
        .navbar-brand svg {
          color: var(--color-primary);
        }
        .navbar-menu {
          display: flex;
          align-items: center;
          gap: var(--spacing-lg);
        }
        .navbar-user {
          display: flex;
          align-items: center;
          gap: var(--spacing-sm);
          color: var(--color-text-secondary);
        }
      \`}</style>
    </nav>
  );
}
```

## App.jsx
```jsx
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Login from './components/Login';
import Dashboard from './components/Dashboard';
import Navbar from './components/Navbar';

function PrivateRoute({ children }) {
  const token = localStorage.getItem('token');
  return token ? children : <Navigate to="/login" />;
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/dashboard"
          element={
            <PrivateRoute>
              <div className="app-container">
                <Navbar />
                <main className="main-content">
                  <Dashboard />
                </main>
              </div>
            </PrivateRoute>
          }
        />
        <Route path="/" element={<Navigate to="/dashboard" />} />
      </Routes>
    </BrowserRouter>
  );
}
```

## main.jsx
```jsx
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './index.css';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
```

---

**INSTRUCTIONS**: Create each file in `frontend/src/components/` directory with the code above.
