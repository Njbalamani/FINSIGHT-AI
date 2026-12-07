import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import api from '../api/client';
import { PageHeader, Badge, riskTone, Table, StatCard, Btn } from '../components/ui';

export default function CustomerProfile() {
  const { id } = useParams();
  const [data, setData] = useState<any>(null);
  const [txns, setTxns] = useState<any[]>([]);
  const [alerts, setAlerts] = useState<any[]>([]);
  const [msg, setMsg] = useState('');
  const load = () => {
    api.get(`/customers/customers/${id}/`).then(r=>setData(r.data));
    api.get('/transactions/transactions/', { params: { sender: id } }).then(r=>setTxns(r.data.results || r.data));
    api.get('/monitoring/alerts/', { params: { customer: id } }).then(r=>setAlerts(r.data.results || r.data));
  };
  useEffect(() => { load(); }, [id]);
  const recalc = async () => { await api.post(`/customers/customers/${id}/recalculate_risk/`); setMsg('Risk recalculated from current data.'); load(); };
  if (!data) return <div className="text-slate-500">Loading...</div>;
  const c = data;
  return (
    <div>
      <PageHeader title={c.display_name} subtitle={`Customer ${c.customer_id} • ${c.customer_type} • ${c.country || 'N/A'}`} right={<Btn kind="secondary" onClick={recalc}>Recalculate Risk</Btn>} />
      {msg && <div className="mb-4 text-sm bg-emerald-50 border border-emerald-200 text-emerald-800 rounded px-3 py-2">{msg}</div>}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <StatCard label="Risk Level" value={<Badge text={c.risk_profile?.risk_level || 'N/A'} tone={riskTone(c.risk_profile?.risk_level) as any} />} sub={`Score: ${c.risk_profile?.risk_score ?? 0}`} />
        <StatCard label="KYC Status" value={<Badge text={c.kyc_record?.status || 'N/A'} tone={c.kyc_record?.status==='VERIFIED'?'green':'amber'} />} sub={c.kyc_record?.verification_level || ''} />
        <StatCard label="PEP" value={c.is_pep ? 'Yes (review)' : 'No'} sub="Manual/demo flag" />
        <StatCard label="Sanctions" value={c.sanctions_status} sub="Provider integration placeholder" />
      </div>
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6 mb-6">
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-panel">
          <h3 className="font-medium text-navy-900 mb-3">Profile</h3>
          <div className="grid grid-cols-2 gap-y-2 text-sm"><div className="text-slate-500">Email</div><div>{c.email||'-'}</div><div className="text-slate-500">Phone</div><div>{c.phone||'-'}</div><div className="text-slate-500">Occupation</div><div>{c.occupation||'-'}</div><div className="text-slate-500">Source of funds</div><div>{c.source_of_funds||'-'}</div><div className="text-slate-500">National ID</div><div className="font-mono">{c.national_id_masked||'-'}</div></div>
        </div>
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-panel">
          <h3 className="font-medium text-navy-900 mb-3">Risk Reasons</h3>
          <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">{(c.risk_profile?.reason_summary||[]).length ? c.risk_profile.reason_summary.map((r:string,i:number)=><li key={i}>{r}</li>) : <li className="list-none text-slate-500">No risk factors recorded.</li>}</ul>
        </div>
      </div>
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div>
          <h3 className="font-medium text-navy-900 mb-3">Recent Transactions (as sender)</h3>
          <Table headers={['ID','Amount','Type','Time','Suspicious']}>
            {txns.slice(0,8).map((t:any)=><tr key={t.id}><td className="px-4 py-3 font-mono text-xs">{t.transaction_id}</td><td className="px-4 py-3">{t.currency} {t.amount}</td><td className="px-4 py-3">{t.transaction_type}</td><td className="px-4 py-3 text-xs">{new Date(t.timestamp).toLocaleString()}</td><td className="px-4 py-3">{t.is_suspicious?<Badge text="Yes" tone="red"/>:<Badge text="No" tone="green"/>}</td></tr>)}
            {txns.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={5}>No transactions.</td></tr>}
          </Table>
        </div>
        <div>
          <h3 className="font-medium text-navy-900 mb-3">Alerts</h3>
          <Table headers={['Alert','Severity','Status','Score']}>
            {alerts.slice(0,8).map((a:any)=><tr key={a.id}><td className="px-4 py-3 font-mono text-xs">{a.alert_id}</td><td className="px-4 py-3"><Badge text={a.severity} tone={riskTone(a.severity) as any}/></td><td className="px-4 py-3">{a.status}</td><td className="px-4 py-3">{a.risk_score}</td></tr>)}
            {alerts.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={4}>No alerts.</td></tr>}
          </Table>
        </div>
      </div>
    </div>
  );
}
