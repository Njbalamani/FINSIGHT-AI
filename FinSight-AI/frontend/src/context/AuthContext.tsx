import React, { useEffect, useState } from 'react';
import api from '../api/client';
import { AuthContext, type User } from './auth';

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(() => {
    const raw = localStorage.getItem('user');
    return raw ? JSON.parse(raw) : null;
  });

  useEffect(() => { if (user) localStorage.setItem('user', JSON.stringify(user)); }, [user]);

  const login = async (username: string, password: string) => {
    const res = await api.post('/auth/login/', { username, password });
    localStorage.setItem('access', res.data.access);
    localStorage.setItem('refresh', res.data.refresh);
    setUser(res.data.user);
  };
  const logout = () => {
    const refresh = localStorage.getItem('refresh');
    api.post('/auth/logout/', { refresh }).catch(() => {});
    localStorage.clear();
    setUser(null);
    window.location.href = '/login';
  };
  return <AuthContext.Provider value={{ user, login, logout }}>{children}</AuthContext.Provider>;
}

