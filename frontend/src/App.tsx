import { Navigate, Route, Routes } from 'react-router-dom';
import { Protected } from './components/Protected';
import AppLayout from './layouts/AppLayout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Customers from './pages/Customers';
import CustomerProfile from './pages/CustomerProfile';
import KYC from './pages/KYC';
import Transactions from './pages/Transactions';
import Monitoring from './pages/Monitoring';
import Rules from './pages/Rules';
import Watchlist from './pages/Watchlist';
import MLAnomalies from './pages/MLAnomalies';
import RiskAssessment from './pages/RiskAssessment';
import NetworkGraph from './pages/NetworkGraph';
import Cases from './pages/Cases';
import CaseDetails from './pages/CaseDetails';
import Reports from './pages/Reports';
import ModelMonitoring from './pages/ModelMonitoring';
import AuditLogs from './pages/AuditLogs';
import UsersRoles from './pages/UsersRoles';
import Settings from './pages/Settings';
import Notifications from './pages/Notifications';

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<Protected />}>
        <Route element={<AppLayout />}>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/customers" element={<Customers />} />
          <Route path="/customers/:id" element={<CustomerProfile />} />
          <Route path="/kyc" element={<KYC />} />
          <Route path="/transactions" element={<Transactions />} />
          <Route path="/monitoring" element={<Monitoring />} />
          <Route path="/rules" element={<Rules />} />
          <Route path="/watchlist" element={<Watchlist />} />
          <Route path="/ml" element={<MLAnomalies />} />
          <Route path="/risk" element={<RiskAssessment />} />
          <Route path="/network" element={<NetworkGraph />} />
          <Route path="/cases" element={<Cases />} />
          <Route path="/cases/:id" element={<CaseDetails />} />
          <Route path="/reports" element={<Reports />} />
          <Route path="/model-monitoring" element={<ModelMonitoring />} />
          <Route path="/audit" element={<AuditLogs />} />
          <Route path="/users" element={<UsersRoles />} />
          <Route path="/settings" element={<Settings />} />
          <Route path="/notifications" element={<Notifications />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}
