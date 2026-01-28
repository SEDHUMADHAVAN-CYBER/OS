import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Shield, Lock, Mail, AlertCircle } from 'lucide-react';
import { authAPI } from '../api';

export default function Login() {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            const response = await authAPI.login(email, password);
            const { access_token, user } = response.data;

            localStorage.setItem('token', access_token);
            localStorage.setItem('user', JSON.stringify(user));

            navigate('/dashboard');
        } catch (err) {
            setError(err.response?.data?.detail || 'Login failed. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const quickLogin = (role) => {
        const credentials = {
            admin: { email: 'admin@platform.local', password: 'admin123' },
            operator: { email: 'operator@platform.local', password: 'operator123' },
            viewer: { email: 'viewer@platform.local', password: 'viewer123' },
        };

        const cred = credentials[role];
        setEmail(cred.email);
        setPassword(cred.password);
    };

    return (
        <div className="login-container">
            <div className="login-background">
                <div className="login-grid"></div>
            </div>

            <div className="login-card animate-slide-in">
                <div className="login-header">
                    <div className="login-icon">
                        <Shield size={48} />
                    </div>
                    <h1 className="login-title">Hardened Container Platform</h1>
                    <p className="login-subtitle">
                        Runtime Threat Detection & Sandboxing
                    </p>
                </div>

                {error && (
                    <div className="alert alert-danger">
                        <AlertCircle size={20} />
                        <span>{error}</span>
                    </div>
                )}

                <form onSubmit={handleSubmit} className="login-form">
                    <div className="form-group">
                        <label className="form-label">
                            <Mail size={16} />
                            Email Address
                        </label>
                        <input
                            type="email"
                            className="form-input"
                            placeholder="admin@platform.local"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                        />
                    </div>

                    <div className="form-group">
                        <label className="form-label">
                            <Lock size={16} />
                            Password
                        </label>
                        <input
                            type="password"
                            className="form-input"
                            placeholder="Enter your password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                        />
                    </div>

                    <button
                        type="submit"
                        className="btn btn-primary btn-lg w-full"
                        disabled={loading}
                    >
                        {loading ? 'Signing in...' : 'Sign In'}
                    </button>
                </form>

                <div className="login-divider">
                    <span>Quick Login (Demo)</span>
                </div>

                <div className="quick-login-buttons">
                    <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => quickLogin('admin')}
                    >
                        Admin
                    </button>
                    <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => quickLogin('operator')}
                    >
                        Operator
                    </button>
                    <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => quickLogin('viewer')}
                    >
                        Viewer
                    </button>
                </div>

                <div className="login-footer">
                    <p>
                        Final Year Project - Cloud Security & Virtualization
                    </p>
                </div>
            </div>

            <style jsx>{`
        .login-container {
          min-height: 100vh;
          display: flex;
          align-items: center;
          justify-content: center;
          padding: var(--spacing-xl);
          position: relative;
          overflow: hidden;
        }

        .login-background {
          position: absolute;
          inset: 0;
          background: radial-gradient(circle at 50% 50%, rgba(99, 102, 241, 0.1) 0%, transparent 50%);
        }

        .login-grid {
          position: absolute;
          inset: 0;
          background-image: 
            linear-gradient(rgba(99, 102, 241, 0.05) 1px, transparent 1px),
            linear-gradient(90deg, rgba(99, 102, 241, 0.05) 1px, transparent 1px);
          background-size: 50px 50px;
          animation: gridMove 20s linear infinite;
        }

        @keyframes gridMove {
          0% { transform: translate(0, 0); }
          100% { transform: translate(50px, 50px); }
        }

        .login-card {
          background: var(--color-surface);
          border: 1px solid var(--color-border);
          border-radius: var(--radius-xl);
          padding: var(--spacing-2xl);
          max-width: 480px;
          width: 100%;
          box-shadow: var(--shadow-xl);
          position: relative;
          z-index: 1;
        }

        .login-header {
          text-align: center;
          margin-bottom: var(--spacing-2xl);
        }

        .login-icon {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          width: 80px;
          height: 80px;
          background: var(--gradient-primary);
          border-radius: var(--radius-xl);
          margin-bottom: var(--spacing-lg);
          color: white;
          box-shadow: var(--shadow-glow);
        }

        .login-title {
          font-size: var(--font-size-2xl);
          font-weight: 800;
          margin-bottom: var(--spacing-sm);
          background: var(--gradient-primary);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          background-clip: text;
        }

        .login-subtitle {
          color: var(--color-text-tertiary);
          font-size: var(--font-size-base);
          margin: 0;
        }

        .login-form {
          margin-bottom: var(--spacing-xl);
        }

        .login-divider {
          text-align: center;
          margin: var(--spacing-xl) 0;
          position: relative;
        }

        .login-divider::before {
          content: '';
          position: absolute;
          top: 50%;
          left: 0;
          right: 0;
          height: 1px;
          background: var(--color-border);
        }

        .login-divider span {
          background: var(--color-surface);
          padding: 0 var(--spacing-md);
          color: var(--color-text-muted);
          font-size: var(--font-size-sm);
          position: relative;
          z-index: 1;
        }

        .quick-login-buttons {
          display: flex;
          gap: var(--spacing-sm);
          margin-bottom: var(--spacing-xl);
        }

        .quick-login-buttons .btn {
          flex: 1;
        }

        .login-footer {
          text-align: center;
          padding-top: var(--spacing-lg);
          border-top: 1px solid var(--color-border);
        }

        .login-footer p {
          color: var(--color-text-muted);
          font-size: var(--font-size-sm);
          margin: 0;
        }

        .alert {
          display: flex;
          align-items: center;
          gap: var(--spacing-sm);
          padding: var(--spacing-md);
          border-radius: var(--radius-md);
          margin-bottom: var(--spacing-lg);
          font-size: var(--font-size-sm);
        }

        .alert-danger {
          background: rgba(239, 68, 68, 0.1);
          border: 1px solid rgba(239, 68, 68, 0.3);
          color: var(--color-danger);
        }

        .form-label {
          display: flex;
          align-items: center;
          gap: var(--spacing-xs);
        }
      `}</style>
        </div>
    );
}
