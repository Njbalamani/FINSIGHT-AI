import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader, StatCard } from '../components/ui';
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid, BarChart, Bar, PieChart, Pie, Cell } from 'recharts';

const COLORS = ['#19305f','#2fbf9b','#d97706','#dc2626','#64748b','#0f766e'];

export default function Dashboard() {
  const [data, setData] = useState<any>(null);
  const [err, setErr] = useState('');
  useEffect(() => { api.get('/core/dashboard/').then(r=>setData(r.data)).catch(e=>setErr(e?.response?.data?.detail || 'Failed to load dashboard')); }, []);
  if (err) return <div className="text-red-600">{err}</div>;
  if (!data) return <div className="text-slate-500">Loading dashboard...</div>;
  const t = data.totals || {};
  const k = data.kyc_status || {};
  const vol = (data.transaction_volume_30d||[]).map((d:any)=>({ ...d, day: String(d.day).slice(5), total: Number(d.total||0) }));
  const alerts = (data.alert_trends_30d||[]).map((d:any)=>({ ...d, day: String(d.day).slice(5) }));
  const rules = (data.rule_distribution||[]).map((r:any)=>({ name: r.rule, value: r.count }));
  const kycPie = [{name:'Verified',value:k.verified||0},{name:'Pending',value:k.pending||0},{name:'Rejected',value:k.rejected||0},{name:'Expired',value:k.expired||0}];
  return (
    <div>
      <PageHeader title="Executive Dashboard" subtitle="Real-time overview from live database metrics (synthetic demo data)." />
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4 mb-6">
        <StatCard label="Total Customers" value={t.customers ?? 0} />
        <StatCard label="Transactions" value={t.transactions ?? 0} sub={`Monitored: ${t.transactions_monitored ?? 0}`} />
        <StatCard label="Alerts Generated" value={t.alerts_generated ?? 0} sub={`Open high/critical: ${t.high_risk_open_alerts ?? 0}`} />
        <StatCard label="Open Investigations" value={t.open_investigations ?? 0} sub={t.avg_case_resolution_hours != null ? `Avg resolution: ${t.avg_case_resolution_hours}h` : 'Resolution time: n/a'} />
        <StatCard label="High-Risk Customers" value={t.high_risk_customers ?? 0} sub="HIGH + CRITICAL" />
        <StatCard label="KYC Verified" value={k.verified ?? 0} sub={`Pending: ${k.pending ?? 0}`} />
        <StatCard label="KYC Rejected/Expired" value={(k.rejected||0)+(k.expired||0)} sub={`Rejected: ${k.rejected||0}, Expired: ${k.expired||0}`} />
        <StatCard label="Active Model" value={data.model_performance?.active_model ? (data.model_performance.version || 'Active') : 'None'} sub={data.model_performance?.active_model || 'No active model'} />
      </div>
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6 mb-6">
        <div className="xl:col-span-2 bg-white rounded-xl border border-slate-200 shadow-panel p-5">
          <div className="font-medium text-navy-900 mb-4">Transaction Volume (30 days)</div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={vol}><defs><linearGradient id="g1" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#19305f" stopOpacity={0.25}/><stop offset="95%" stopColor="#19305f" stopOpacity={0}/></linearGradient></defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" /><XAxis dataKey="day" tick={{fontSize:12}} /><YAxis tick={{fontSize:12}} /><Tooltip />
                <Area type="monotone" dataKey="total" stroke="#19305f" fill="url(#g1)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 shadow-panel p-5">
          <div className="font-medium text-navy-900 mb-4">KYC Status</div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart><Pie data={kycPie} dataKey="value" nameKey="name" innerRadius={60} outerRadius={90} paddingAngle={2}>{kycPie.map((_,i)=><Cell key={i} fill={COLORS[i%COLORS.length]} />)}</Pie><Tooltip /></PieChart>
            </ResponsiveContainer>
          </div>
          <div className="grid grid-cols-2 gap-2 text-xs text-slate-600">{kycPie.map((k,i)=><div key={k.name} className="flex items-center gap-2"><span className="h-2.5 w-2.5 rounded-full" style={{background:COLORS[i]}}></span>{k.name}: {k.value}</div>)}</div>
        </div>
      </div>
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 shadow-panel p-5">
          <div className="font-medium text-navy-900 mb-4">Alert Trends (30 days)</div>
          <div className="h-72"><ResponsiveContainer width="100%" height="100%"><BarChart data={alerts}><CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" /><XAxis dataKey="day" tick={{fontSize:12}}/><YAxis tick={{fontSize:12}} allowDecimals={false}/><Tooltip /><Bar dataKey="count" fill="#2fbf9b" radius={[4,4,0,0]} /></BarChart></ResponsiveContainer></div>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 shadow-panel p-5">
          <div className="font-medium text-navy-900 mb-2">Rule-wise Alert Distribution</div>
          <div className="text-xs text-slate-500 mb-4">Top triggered rules/alert sources</div>
          <div className="space-y-3">
            {rules.length===0 && <div className="text-sm text-slate-500">No alerts yet.</div>}
            {rules.map((r:any)=> {
              const max = Math.max(...rules.map((x:any)=>x.value), 1);
              return <div key={r.name}><div className="flex justify-between text-sm mb-1"><span className="text-slate-700">{r.name}</span><span className="text-slate-500">{r.value}</span></div><div className="h-2 bg-slate-100 rounded"><div className="h-2 bg-navy-800 rounded" style={{width:`${(r.value/max)*100}%`}} /></div></div>;
            })}
          </div>
          <div className="mt-6 pt-4 border-t border-slate-100 text-sm">
            <div className="font-medium text-navy-900 mb-1">Active ML Model</div>
            {data.model_performance?.active_model ? (
              <div className="text-slate-600">
                <div>{data.model_performance.active_model} ({data.model_performance.version})</div>
                <div className="text-xs text-slate-500 mt-1">Precision: {data.model_performance.metrics?.precision ?? 'n/a'} | Recall: {data.model_performance.metrics?.recall ?? 'n/a'} | F1: {data.model_performance.metrics?.f1_score ?? 'n/a'} | ROC-AUC: {data.model_performance.metrics?.roc_auc ?? 'n/a'}</div>
              </div>
            ) : <div className="text-slate-500">No active model.</div>}
          </div>
        </div>
      </div>
    </div>
  );
}
