import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader, Table, Badge, Btn, riskTone } from '../components/ui';

export default function Monitoring() {
  const [alerts, setAlerts] = useState<any[]>([]);
  const [status, setStatus] = useState('');
  const [summary, setSummary] = useState<any>(null);
  const load = () => {
    api.get('/monitoring/alerts/', { params: { status: status || undefined } }).then(r=>setAlerts(r.data.results || r.data));
    api.get('/monitoring/alerts/summary/').then(r=>setSummary(r.data)).catch(()=>{});
  };
  useEffect(()=>{ load(); }, [status]);
  const setAlertStatus = async (id:number, s:string) => { await api.post(`/monitoring/alerts/${id}/update_status/`, { status: s }); load(); };
  const createCase = async (id:number) => { await api.post(`/monitoring/alerts/${id}/create_case/`); load(); alert('Case created/linked for alert.'); };
  const exportCsv = () => {
    const rows = alerts.map(a => ({alert_id:a.alert_id,source:a.source,severity:a.severity,status:a.status,customer:a.customer_name||'',transaction:a.transaction_id_str||'',rule:a.rule_name||a.title,risk_score:a.risk_score}));
    const header = Object.keys(rows[0] || {alert_id:'',source:'',severity:'',status:'',customer:'',transaction:'',rule:'',risk_score:''});
    const csv = [header.join(','), ...rows.map(r=>header.map(h=>`"${String((r as any)[h] ?? '').replace(/"/g,'""')}"`).join(','))].join('\n');
    const blob = new Blob([csv], {type:'text/csv'}); const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href=url; a.download='alerts_export.csv'; a.click(); URL.revokeObjectURL(url);
  };
  return (
    <div>
      <PageHeader title="AML Monitoring" subtitle="Rule and ML-generated alerts. Alerts are investigation signals, not proof of criminal activity." right={<Btn kind="secondary" onClick={exportCsv}>Export CSV</Btn>} />
      {summary && <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
        <div className="bg-white border border-slate-200 rounded-lg p-3"><div className="text-xs text-slate-500">Total alerts</div><div className="text-xl font-semibold">{summary.total}</div></div>
        <div className="bg-white border border-slate-200 rounded-lg p-3"><div className="text-xs text-slate-500">Open alerts</div><div className="text-xl font-semibold">{summary.open}</div></div>
        <div className="bg-white border border-slate-200 rounded-lg p-3"><div className="text-xs text-slate-500">Open critical</div><div className="text-xl font-semibold text-red-700">{summary.critical_open}</div></div>
        <div className="bg-white border border-slate-200 rounded-lg p-3"><div className="text-xs text-slate-500">Open high</div><div className="text-xl font-semibold text-amber-700">{summary.high_open}</div></div>
      </div>}
      <div className="mb-4 flex gap-2 flex-wrap">
        {['','NEW','ASSIGNED','UNDER_INVESTIGATION','ESCALATED','CLOSED','FALSE_POSITIVE'].map(s=>(
          <button key={s} onClick={()=>setStatus(s)} className={`px-3 py-1.5 rounded text-sm border ${status===s?'bg-navy-900 text-white border-navy-900':'bg-white border-slate-300 text-slate-700'}`}>{s||'All'}</button>
        ))}
      </div>
      <Table headers={['Alert ID','Source','Severity','Status','Customer','Transaction','Rule/Reason','Score','Actions']}>
        {alerts.map((a:any)=>(
          <tr key={a.id}>
            <td className="px-4 py-3 font-mono text-xs">{a.alert_id}</td>
            <td className="px-4 py-3"><Badge text={a.source} tone={a.source==='ML'?'blue':'slate'} /></td>
            <td className="px-4 py-3"><Badge text={a.severity} tone={riskTone(a.severity) as any} /></td>
            <td className="px-4 py-3">{a.status}</td>
            <td className="px-4 py-3">{a.customer_name || '-'}</td>
            <td className="px-4 py-3 font-mono text-xs">{a.transaction_id_str || '-'}</td>
            <td className="px-4 py-3 text-slate-600 max-w-xs truncate" title={a.title}>{a.rule_name || a.title}</td>
            <td className="px-4 py-3">{a.risk_score}</td>
            <td className="px-4 py-3 flex gap-2 flex-wrap">
              <Btn kind="secondary" onClick={()=>setAlertStatus(a.id,'UNDER_INVESTIGATION')}>Investigate</Btn>
              <Btn kind="secondary" onClick={()=>createCase(a.id)}>Create Case</Btn>
              <Btn kind="secondary" onClick={()=>setAlertStatus(a.id,'FALSE_POSITIVE')}>False Positive</Btn>
            </td>
          </tr>
        ))}
        {alerts.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={9}>No alerts.</td></tr>}
      </Table>
    </div>
  );
}
