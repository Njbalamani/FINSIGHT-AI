import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api/client';
import { PageHeader, Table, Badge, Btn, Input, Select } from '../components/ui';

export default function Cases() {
  const [rows, setRows] = useState<any[]>([]);
  const [status, setStatus] = useState('');
  const [form, setForm] = useState({ case_id:'', title:'', description:'', priority:'MEDIUM' });
  const [msg, setMsg] = useState('');
  const load = () => api.get('/cases/cases/', { params: { status: status || undefined } }).then(r=>setRows(r.data.results || r.data));
  useEffect(()=>{ load(); }, [status]);
  const create = async (e:any) => {
    e.preventDefault(); setMsg('');
    try { await api.post('/cases/cases/', form); setForm({ case_id:'', title:'', description:'', priority:'MEDIUM' }); load(); }
    catch (e:any) { setMsg(e?.response?.data?.detail || 'Failed to create case (case_id must be unique).'); }
  };
  return (
    <div>
      <PageHeader title="Investigation Cases" subtitle="Case workflow for AML investigations. All status changes are recorded in audit/history." />
      <form onSubmit={create} className="bg-white border border-slate-200 rounded-xl p-5 mb-6 grid grid-cols-1 md:grid-cols-4 gap-3">
        <Input placeholder="Case ID (e.g. CASE-001)" value={form.case_id} onChange={(e:any)=>setForm({...form,case_id:e.target.value})} required />
        <Input placeholder="Title" value={form.title} onChange={(e:any)=>setForm({...form,title:e.target.value})} required />
        <Select value={form.priority} onChange={(e:any)=>setForm({...form,priority:e.target.value})}><option>LOW</option><option>MEDIUM</option><option>HIGH</option><option>CRITICAL</option></Select>
        <div className="flex items-end"><Btn type="submit">Create Case</Btn></div>
        <div className="md:col-span-4"><Input placeholder="Description" value={form.description} onChange={(e:any)=>setForm({...form,description:e.target.value})} /></div>
      </form>
      {msg && <div className="mb-4 text-sm text-red-700 bg-red-50 border border-red-100 rounded px-3 py-2">{msg}</div>}
      <div className="mb-4 flex gap-2 flex-wrap">{['','NEW','ASSIGNED','UNDER_INVESTIGATION','ESCALATED','AWAITING_REVIEW','CLOSED','FALSE_POSITIVE'].map(s=> <button key={s} onClick={()=>setStatus(s)} className={`px-3 py-1.5 rounded text-sm border ${status===s?'bg-navy-900 text-white border-navy-900':'bg-white border-slate-300 text-slate-700'}`}>{s||'All'}</button>)}</div>
      <Table headers={['Case ID','Title','Priority','Status','Customer','Assigned To','Created','']}>
        {rows.map((c:any)=>(
          <tr key={c.id}>
            <td className="px-4 py-3 font-mono text-xs">{c.case_id}</td>
            <td className="px-4 py-3 font-medium">{c.title}</td>
            <td className="px-4 py-3"><Badge text={c.priority} tone={c.priority==='CRITICAL'||c.priority==='HIGH'?'red':c.priority==='MEDIUM'?'amber':'green'} /></td>
            <td className="px-4 py-3">{c.status}</td>
            <td className="px-4 py-3">{c.customer_name || '-'}</td>
            <td className="px-4 py-3">{c.assigned_to_name || '-'}</td>
            <td className="px-4 py-3 text-xs">{new Date(c.created_at).toLocaleString()}</td>
            <td className="px-4 py-3 text-right"><Link className="text-navy-800 hover:underline font-medium" to={`/cases/${c.id}`}>Open</Link></td>
          </tr>
        ))}
        {rows.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={8}>No cases.</td></tr>}
      </Table>
    </div>
  );
}
