import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/auth';
import { Shield } from 'lucide-react';

export default function Login() {
  const { login } = useAuth();
  const nav = useNavigate();
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('Password123!');
  const [err, setErr] = useState('');
  const [loading, setLoading] = useState(false);
  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setErr(''); setLoading(true);
    try { await login(username, password); nav('/dashboard'); }
    catch (e: any) { setErr(e?.response?.data?.detail || 'Login failed. Check credentials.'); }
    finally { setLoading(false); }
  };
  return (
    <div className="min-h-screen bg-navy-950 flex items-center justify-center p-6">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="inline-flex h-14 w-14 rounded-2xl bg-emerald-accent/15 text-emerald-accent items-center justify-center mb-4"><Shield size={28} /></div>
          <h1 className="text-3xl font-semibold text-white">FinSight AI</h1>
          <p className="text-slate-400 mt-2 text-sm">AI-Powered Financial Risk, AML & Compliance Intelligence</p>
        </div>
        <form onSubmit={submit} className="bg-white rounded-2xl shadow-panel p-7 space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Username</label>
            <input value={username} onChange={e=>setUsername(e.target.value)} className="w-full border border-slate-300 rounded-md px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-navy-700/20" />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Password</label>
            <input type="password" value={password} onChange={e=>setPassword(e.target.value)} className="w-full border border-slate-300 rounded-md px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-navy-700/20" />
          </div>
          {err && <div className="text-sm text-red-600 bg-red-50 border border-red-100 rounded px-3 py-2">{err}</div>}
          <button disabled={loading} className="w-full bg-navy-900 hover:bg-navy-800 text-white rounded-md py-2.5 text-sm font-medium disabled:opacity-50">{loading?'Signing in...':'Sign in'}</button>
          <div className="text-xs text-slate-500 bg-slate-50 border border-slate-200 rounded p-3">
            Demo users: admin / compliance / investigator / analyst / kyc / auditor<br/>Password: <span className="font-mono">Password123!</span>
          </div>
        </form>
        <p className="text-center text-xs text-slate-500 mt-4">Synthetic demo environment. No real financial data.</p>
      </div>
    </div>
  );
}
