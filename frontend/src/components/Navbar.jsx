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
            <style jsx>{`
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
      `}</style>
        </nav>
    );
}
