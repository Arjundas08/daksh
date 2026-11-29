import React, { createContext, useContext, useEffect, useState } from 'react';
import { apiJson, getStoredTokens, setStoredTokens } from '../utils/api';

const AuthContext = createContext(null);
const USER_STORAGE_KEY = 'daksh_user';
const ROLE_STORAGE_KEY = 'daksh_role';

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const raw = localStorage.getItem(USER_STORAGE_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  });
  const [role, setRole] = useState(() => localStorage.getItem(ROLE_STORAGE_KEY) || null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const tokens = getStoredTokens();
    if (!tokens?.access_token) {
      setLoading(false);
      return;
    }
    apiJson('/api/auth/me')
      .then((data) => {
        setUser(data.user);
        setRole(data.role);
        localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(data.user));
        localStorage.setItem(ROLE_STORAGE_KEY, data.role);
      })
      .catch(() => {
        setStoredTokens(null);
        localStorage.removeItem(USER_STORAGE_KEY);
        localStorage.removeItem(ROLE_STORAGE_KEY);
        setUser(null);
        setRole(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const saveSession = (userData, userRole, tokens) => {
    if (tokens) setStoredTokens(tokens);
    setUser(userData);
    setRole(userRole);
    localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(userData));
    localStorage.setItem(ROLE_STORAGE_KEY, userRole);
  };

  const updateUser = (userData) => {
    setUser(userData);
    localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(userData));
  };

  const logout = () => {
    setStoredTokens(null);
    localStorage.removeItem(USER_STORAGE_KEY);
    localStorage.removeItem(ROLE_STORAGE_KEY);
    setUser(null);
    setRole(null);
  };

  return (
    <AuthContext.Provider value={{ user, role, loading, saveSession, updateUser, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
