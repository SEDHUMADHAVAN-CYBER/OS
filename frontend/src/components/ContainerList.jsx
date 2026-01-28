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
        return <p className="text-center" style={{ color: 'var(--color-text-tertiary)' }}>No containers running</p>;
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
            <style jsx>{`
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
      `}</style>
        </div>
    );
};
