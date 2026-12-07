import { Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '../context/auth';

export function Protected() {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  return <Outlet />;
}
