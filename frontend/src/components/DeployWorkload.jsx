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
                            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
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
                            onChange={(e) => setFormData({ ...formData, image: e.target.value })}
                            placeholder="nginx:alpine"
                            required
                        />
                    </div>

                    <div className="form-group">
                        <label className="form-label">Runtime Type</label>
                        <select
                            className="form-select"
                            value={formData.runtime}
                            onChange={(e) => setFormData({ ...formData, runtime: e.target.value })}
                        >
                            <option value="normal">Normal (containerd)</option>
                            <option value="kata">Sandboxed (Kata Containers)</option>
                        </select>
                        {formData.runtime === 'kata' && (
                            <p style={{ fontSize: 'var(--font-size-sm)', color: 'var(--color-text-muted)', marginTop: 'var(--spacing-xs)' }}>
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
                            onChange={(e) => setFormData({ ...formData, namespace: e.target.value })}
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

                <style jsx>{`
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
        `}</style>
            </div>
        </div>
    );
}
