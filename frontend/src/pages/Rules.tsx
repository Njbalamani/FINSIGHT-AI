import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader, Table, Badge, Btn, Input, Select } from '../components/ui';

const empty = { rule_id:'', name:'', description:'', rule_type:'LARGE_AMOUNT', severity:'MEDIUM', is_enabled:true, threshold:'{"amount":10000}' };
export default function Rules() {
  const [rows, setRows] = useState<any[]>([]);
  const [form, setForm] = useState<any>(empty);
  const [msg, setMsg] = useState('');
  const load = () => api.get('/monitoring/rules/').then(r=>setRows(r.data.results || r.data));
  useEffect(()=>{ load(); }, []);
  const save = async (e:any) => {
    e.preventDefault(); setMsg('');
    try {
      const payload = { ...form, threshold: JSON.parse(form.threshold || '{}') };
      await api.post('/monitoring/rules/', payload);
      setForm(empty); load(); setMsg('Rule created.');
    } catch (err:any) { setMsg(err?.response?.data?.detail || 'Failed to create rule (check JSON threshold / permissions).'); }
  };
  const toggle = async (r:any) => { await api.patch(`/monitoring/rules/${r.id}/`, { is_enabled: !r.is_enabled }); load(); };
  const seed = async () => { await api.post('/monitoring/rules/seed_defaults/'); load(); };
  return (
    <div>
      <PageHeader title="Rule Management" subtitle="Configurable AML monitoring rules. Thresholds are stored as JSON for flexibility." right={<Btn kind="secondary" onClick={seed}>Seed Default Rules</Btn>} />
      {msg && <div className="mb-4 text-sm bg-slate-50 border border-slate-200 rounded px-3 py-2">{msg}</div>}
      <form onSubmit={save} className="bg-white border border-slate-200 rounded-xl p-5 mb-6 grid grid-cols-1 md:grid-cols-4 gap-3">
        <Input placeholder="Rule ID (e.g. R011)" value={form.rule_id} onChange={(e:any)=>setForm({...form,rule_id:e.target.value})} required />
        <Input placeholder="Name" value={form.name} onChange={(e:any)=>setForm({...form,name:e.target.value})} required />
        <Select value={form.rule_type} onChange={(e:any)=>setForm({...form,rule_type:e.target.value})}>
          {['LARGE_AMOUNT','RAPID_REPEAT','STRUCTURING','HIGH_FREQUENCY','CIRCULAR','DORMANT_ACTIVITY','CROSS_BORDER','BEHAVIOR_CHANGE','HIGH_RISK_COUNTERPARTY','UNUSUAL_ACCOUNT_TRANSFER'].map(t=><option key={t} value={t}>{t}</option>)}
        </Select>
        <Select value={form.severity} onChange={(e:any)=>setForm({...form,severity:e.target.value})}><option>LOW</option><option>MEDIUM</option><option>HIGH</option><option>CRITICAL</option></Select>
        <div className="md:col-span-2"><Input placeholder='Threshold JSON e.g. {"amount":10000}' value={form.threshold} onChange={(e:any)=>setForm({...form,threshold:e.target.value})} /></div>
        <div className="md:col-span-2"><Input placeholder="Description" value={form.description} onChange={(e:any)=>setForm({...form,description:e.target.value})} /></div>
        <div className="md:col-span-4 flex justify-end"><Btn type="submit">Create Rule</Btn></div>
      </form>
      <Table headers={['Rule ID','Name','Type','Severity','Enabled','Threshold','Action']}>
        {rows.map((r:any)=>(
          <tr key={r.id}>
            <td className="px-4 py-3 font-mono text-xs">{r.rule_id}</td>
            <td className="px-4 py-3 font-medium">{r.name}</td>
            <td className="px-4 py-3 text-xs">{r.rule_type}</td>
            <td className="px-4 py-3"><Badge text={r.severity} tone={r.severity==='CRITICAL'||r.severity==='HIGH'?'red':r.severity==='MEDIUM'?'amber':'green'} /></td>
            <td className="px-4 py-3">{r.is_enabled ? <Badge text="Enabled" tone="green"/> : <Badge text="Disabled" tone="slate"/>}</td>
            <td className="px-4 py-3 font-mono text-xs text-slate-600">{JSON.stringify(r.threshold)}</td>
            <td className="px-4 py-3"><Btn kind="secondary" onClick={()=>toggle(r)}>{r.is_enabled?'Disable':'Enable'}</Btn></td>
          </tr>
        ))}
        {rows.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={7}>No rules. Click "Seed Default Rules".</td></tr>}
      </Table>
    </div>
  );
}
