import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader } from '../components/ui';

export default function Settings() {
  const [s, setS] = useState<any>(null);
  const [err, setErr] = useState('');
  useEffect(()=>{ api.get('/core/settings/').then(r=>setS(r.data)).catch(e=>setErr(e?.response?.data?.detail || 'Settings unavailable (requires admin/compliance role).')); }, []);
  return (
    <div>
      <PageHeader title="System Settings" subtitle="Runtime configuration snapshot (read-only). Secrets are not exposed." />
      {err && <div className="text-sm text-amber-800 bg-amber-50 border border-amber-200 rounded px-3 py-2 mb-4">{err}</div>}
      {s && <div className="bg-white border border-slate-200 rounded-xl shadow-panel p-5 grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
        {Object.entries(s).map(([k,v])=> (
          <div key={k} className="border-b border-slate-50 pb-2">
            <div className="text-slate-500 text-xs uppercase tracking-wide">{k}</div>
            <div className="text-slate-800 font-mono text-xs mt-1 break-all">{typeof v === 'string' ? v : JSON.stringify(v)}</div>
          </div>
        ))}
      </div>}
      <div className="mt-6 text-sm text-slate-600 bg-white border border-slate-200 rounded-xl p-5">
        <h3 className="font-medium text-navy-900 mb-2">Integration Notes</h3>
        <ul className="list-disc pl-5 space-y-1">
          <li>KYC/Sanctions screening uses a provider-interface placeholder; no real external screening is performed.</li>
          <li>ML models are trained on clearly labeled synthetic demo data when no real dataset is configured.</li>
          <li>Reports are internal investigation outputs and not official regulatory filings.</li>
        </ul>
      </div>
    </div>
  );
}
