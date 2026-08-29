import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { UserProfile, superAdminLogin, superAdminLogout, getSuperAdminProfile } from '../services/authService';

interface AuthContextType {
  user: UserProfile | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;
  login: (u: string, p: string) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(() => {
    const savedUser = localStorage.getItem('superadmin_user');
    return savedUser ? JSON.parse(savedUser) : null;
  });
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('superadmin_token'));
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    const verifyAuth = async () => {
      if (token) {
        try {
          const profile = await getSuperAdminProfile();
          setUser(profile);
          localStorage.setItem('superadmin_user', JSON.stringify(profile));
        } catch (err) {
          console.error('Session expired or invalid token:', err);
          setUser(null);
          setToken(null);
          localStorage.removeItem('superadmin_token');
          localStorage.removeItem('superadmin_user');
        }
      }
      setLoading(false);
    };
    verifyAuth();
  }, [token]);

  const login = async (u: string, p: string) => {
    const res = await superAdminLogin(u, p);
    setToken(res.token);
    const userProfile = { username: res.username, email: res.email, is_superuser: res.is_superuser };
    setUser(userProfile);
    localStorage.setItem('superadmin_token', res.token);
    localStorage.setItem('superadmin_user', JSON.stringify(userProfile));
  };

  const logout = async () => {
    await superAdminLogout();
    setUser(null);
    setToken(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: !!token && !!user?.is_superuser,
        loading,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
