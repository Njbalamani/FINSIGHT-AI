import { NavLink, Outlet } from 'react-router-dom';
import { useAuth } from '../context/auth';
import { useEffect, useState } from 'react';
import api from '../api/client';
import { LayoutDashboard, Users, UserCheck, ArrowLeftRight, ShieldAlert, Scale, BrainCircuit, Activity, Network, Briefcase, FileText, LineChart, ScrollText, UserCog, Settings, LogOut, Bell, Radar } from 'lucide-react';

const nav = [
  { to: '/dashboard', label: 'Executive Dashboard', icon: LayoutDashboard },
  { to: '/customers', label: 'Customers', icon: Users },
  { to: '/kyc', label: 'KYC Management', icon: UserCheck },
  { to: '/transactions', label: 'Transactions', icon: ArrowLeftRight },
  { to: '/monitoring', label: 'AML Monitoring', icon: ShieldAlert },
  { to: '/rules', label: 'Rule Management', icon: Scale },
  { to: '/watchlist', label: 'Watchlist', icon: Radar },
  { to: '/ml', label: 'AI Anomalies', icon: BrainCircuit },
  { to: '/risk', label: 'Risk Assessment', icon: Activity },
  { to: '/network', label: 'Network Graph', icon: Network },
  { to: '/cases', label: 'Cases', icon: Briefcase },
  { to: '/reports', label: 'Reports', icon: FileText },
  { to: '/model-monitoring', label: 'Model Monitoring', icon: LineChart },
  { to: '/audit', label: 'Audit Logs', icon: ScrollText },
  { to: '/users', label: 'Users & Roles', icon: UserCog },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export default function AppLayout() {
  const { user, logout } = useAuth();
  const [unread, setUnread] = useState(0);
  useEffect(() => { api.get('/core/notifications/unread_count/').then(r=>setUnread(r.data.count||0)).catch(()=>{}); }, []);
  return (
    <div className="min-h-screen bg-slate-100 flex">
      <aside className="w-72 bg-navy-950 text-slate-200 flex flex-col border-r border-navy-800">
        <div className="px-5 py-5 border-b border-navy-800">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-lg bg-emerald-accent/15 text-emerald-accent flex items-center justify-center font-bold">FS</div>
            <div>
              <div className="text-white font-semibold tracking-wide">FinSight AI</div>
              <div className="text-xs text-slate-400">Financial Crime Intelligence</div>
            </div>
          </div>
        </div>
        <nav className="flex-1 overflow-y-auto py-3 px-3 space-y-1">
          {nav.map(({to,label,icon:Icon}) => (
            <NavLink key={to} to={to} className={({isActive}) => `flex items-center gap-3 px-3 py-2.5 rounded-md text-sm transition ${isActive ? 'bg-white/10 text-white' : 'text-slate-300 hover:bg-white/5 hover:text-white'}`}>
              <Icon size={17} /><span>{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="p-4 border-t border-navy-800 text-xs text-slate-400">
          <div className="text-slate-200 font-medium">{user?.username}</div>
          <div>{user?.role?.name || 'No role'}</div>
        </div>
      </aside>
      <div className="flex-1 min-w-0 flex flex-col">
        <header className="h-16 bg-white border-b border-slate-200 px-6 flex items-center justify-between sticky top-0 z-10">
          <div>
            <div className="text-sm text-slate-500">Enterprise Compliance Platform</div>
            <div className="text-xs text-amber-700 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded inline-block mt-0.5">Demo environment: synthetic data only</div>
          </div>
          <div className="flex items-center gap-4">
            <NavLink to="/notifications" className="relative text-slate-500 hover:text-slate-900"><Bell size={18} />{unread>0 && <span className="absolute -top-2 -right-2 bg-red-600 text-white text-[10px] rounded-full px-1 min-w-4 text-center">{unread}</span>}</NavLink>
            <button onClick={logout} className="inline-flex items-center gap-2 text-sm text-slate-600 hover:text-slate-900"><LogOut size={16}/>Logout</button>
          </div>
        </header>
        <main className="p-6 min-w-0"><Outlet /></main>
      </div>
    </div>
  );
}
