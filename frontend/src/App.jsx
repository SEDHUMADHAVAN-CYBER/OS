import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Dashboard from './components/Dashboard';
import Navbar from './components/Navbar';
import { useEffect, useState } from 'react';
import { authAPI } from './api';

// Auto-login as admin for demo
function AutoLogin() {
    const [isReady, setIsReady] = useState(false);

    useEffect(() => {
        const autoLogin = async () => {
            // Check if already logged in
            const existingToken = localStorage.getItem('token');
            if (existingToken && existingToken !== 'demo-token-12345') {
                setIsReady(true);
                return;
            }

            try {
                // Perform actual login to get real JWT token
                const response = await authAPI.login('admin@platform.local', 'admin123');
                const { access_token, user } = response.data;

                localStorage.setItem('token', access_token);
                localStorage.setItem('user', JSON.stringify(user));

                console.log('Auto-login successful');
                setIsReady(true);
            } catch (error) {
                console.error('Auto-login failed:', error);
                // Set demo data as fallback
                const demoUser = {
                    id: "user_001",
                    email: "admin@platform.local",
                    name: "Demo Admin",
                    role: "admin"
                };
                localStorage.setItem('user', JSON.stringify(demoUser));
                setIsReady(true);
            }
        };

        autoLogin();
    }, []);

    return null;
}

export default function App() {
    return (
        <BrowserRouter>
            <AutoLogin />
            <Routes>
                <Route
                    path="/"
                    element={
                        <div className="app-container">
                            <Navbar />
                            <main className="main-content">
                                <Dashboard />
                            </main>
                        </div>
                    }
                />
                <Route path="*" element={<Navigate to="/" />} />
            </Routes>
        </BrowserRouter>
    );
}
