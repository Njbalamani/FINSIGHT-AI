import axios from 'axios';

const api = axios.create({ baseURL: '/api' });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let refreshing: Promise<string | null> | null = null;
api.interceptors.response.use(r => r, async (err) => {
  const original = err.config;
  if (err.response?.status === 401 && !original._retry && localStorage.getItem('refresh')) {
    original._retry = true;
    refreshing = refreshing || (async () => {
      try {
        const res = await axios.post('/api/auth/refresh/', { refresh: localStorage.getItem('refresh') });
        localStorage.setItem('access', res.data.access);
        if (res.data.refresh) localStorage.setItem('refresh', res.data.refresh);
        return res.data.access;
      } catch {
        localStorage.removeItem('access'); localStorage.removeItem('refresh'); localStorage.removeItem('user');
        window.location.href = '/login';
        return null;
      } finally { refreshing = null; }
    })();
    const token = await refreshing;
    if (token) { original.headers.Authorization = `Bearer ${token}`; return api(original); }
  }
  return Promise.reject(err);
});

export default api;
