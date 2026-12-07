import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader, Table, Btn, Input, Select, Badge } from '../components/ui';

export default function Watchlist() {
  const [rows, setRows] = useState<any[]>([]);
  const [form, setForm] = useState({ entry_type:'COUNTRY', value:'', reason:'', risk_level:'HIGH', source:'INTERNAL_DEMO', is_active:true });
  const [msg, setMsg] = useState('');
  const load = () => api.get('/monitoring/watchlist/').then(r=>setRows(r.data.results || r.data));
  useEffect(()=>{ load(); }, []);
  const save = async (e:any) => { e.preventDefault(); setMsg(''); try { await api.post('/monitoring/watchlist/', form); setForm({ entry_type:'COUNTRY', value:'', reason:'', risk_level:'HIGH', source:'INTERNAL_DEMO', is_active:true }); load(); setMsg('Watchlist entry added.'); } catch { setMsg('Failed to add entry (check permissions).'); } };
  const toggle = async (r:any) => { await api.patch(`/monitoring/watchlist/${r.id}/`, { is_active: !r.is_active }); load(); };
  const remove = async (id:number) => { await api.delete(`/monitoring/watchlist/${id}/`); load(); };
  return (
    <div>
      <PageHeader title="Watchlist Management" subtitle="Internal demo watchlist used by the rule engine (name/account/country/customer/keyword). Not a real sanctions provider feed." />
      {msg && <div className="mb-4 text-sm bg-slate-50 border border-slate-200 rounded px-3 py-2">{msg}</div>}
      <form onSubmit={save} className="bg-white border border-slate-200 rounded-xl p-5 mb-6 grid grid-cols-1 md:grid-cols-4 gap-3">
        <Select value={form.entry_type} onChange={(e:any)=>setForm({...form,entry_type:e.target.value})}><option>NAME</option><option>ACCOUNT</option><option>COUNTRY</option><option>CUSTOMER_ID</option><option>KEYWORD</option></Select>
        <Input placeholder="Value (e.g. AE, CUST-1004, ACCT-1002-DORM)" value={form.value} onChange={(e:any)=>setForm({...form,value:e.target.value})} required />
        <Select value={form.risk_level} onChange={(e:any)=>setForm({...form,risk_level:e.target.value})}><option>LOW</option><option>MEDIUM</option><option>HIGH</option><option>CRITICAL</option></Select>
        <Input placeholder="Source" value={form.source} onChange={(e:any)=>setForm({...form,source:e.target.value})} />
        <div className="md:col-span-3"><Input placeholder="Reason / notes" value={form.reason} onChange={(e:any)=>setForm({...form,reason:e.target.value})} /></div>
        <div className="flex items-end"><Btn type="submit">Add Entry</Btn></div>
      </form>
      <Table headers={['Type','Value','Risk','Active','Source','Reason','Actions']}>
        {rows.map((r:any)=>(<tr key={r.id}><td className="px-4 py-3">{r.entry_type}</td><td className="px-4 py-3 font-mono text-xs">{r.value}</td><td className="px-4 py-3"><Badge text={r.risk_level} tone={r.risk_level==='CRITICAL'||r.risk_level==='HIGH'?'red':r.risk_level==='MEDIUM'?'amber':'green'} /></td><td className="px-4 py-3">{r.is_active ? <Badge text="Active" tone="green"/> : <Badge text="Inactive" tone="slate"/>}</td><td className="px-4 py-3 text-xs">{r.source}</td><td className="px-4 py-3 text-xs text-slate-600">{r.reason||'-'}</td><td className="px-4 py-3 flex gap-2"><Btn kind="secondary" onClick={()=>toggle(r)}>{r.is_active?'Disable':'Enable'}</Btn><Btn kind="danger" onClick={()=>remove(r.id)}>Delete</Btn></td></tr>))}
        {rows.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={7}>No watchlist entries.</td></tr>}
      </Table>
    </div>
  );
}
