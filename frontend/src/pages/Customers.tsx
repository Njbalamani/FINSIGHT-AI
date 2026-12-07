import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api/client';
import { PageHeader, Table, Badge, riskTone, Btn, Input, Select } from '../components/ui';

export default function Customers() {
  const [rows, setRows] = useState<any[]>([]);
  const [q, setQ] = useState('');
  const [risk, setRisk] = useState('');
  const [show, setShow] = useState(false);
  const [form, setForm] = useState<any>({ customer_id:'', customer_type:'INDIVIDUAL', first_name:'', last_name:'', business_name:'', email:'', country:'', is_pep:false, sanctions_status:'NOT_SCREENED' });
  const load = () => { api.get('/customers/customers/', { params: { search: q || undefined, 'risk_profile__risk_level': risk || undefined } }).then(r=>setRows(r.data.results || r.data)); };
  useEffect(()=>{ load(); }, [risk]);
  const create = async (e:any) => { e.preventDefault(); await api.post('/customers/customers/', form); setShow(false); setForm({ customer_id:'', customer_type:'INDIVIDUAL', first_name:'', last_name:'', business_name:'', email:'', country:'', is_pep:false, sanctions_status:'NOT_SCREENED' }); load(); };
  return (
    <div>
      <PageHeader title="Customer Management" subtitle="Customer profiles, KYC linkage, and risk classifications." right={<Btn onClick={()=>setShow(s=>!s)}>{show?'Close':'Add Customer'}</Btn>} />
      {show && <form onSubmit={create} className="bg-white border border-slate-200 rounded-xl p-5 mb-6 grid grid-cols-1 md:grid-cols-4 gap-3">
        <Input placeholder="Customer ID" value={form.customer_id} onChange={(e:any)=>setForm({...form,customer_id:e.target.value})} required />
        <Select value={form.customer_type} onChange={(e:any)=>setForm({...form,customer_type:e.target.value})}><option value="INDIVIDUAL">Individual</option><option value="BUSINESS">Business</option></Select>
        <Input placeholder="First name" value={form.first_name} onChange={(e:any)=>setForm({...form,first_name:e.target.value})} />
        <Input placeholder="Last name" value={form.last_name} onChange={(e:any)=>setForm({...form,last_name:e.target.value})} />
        <Input placeholder="Business name" value={form.business_name} onChange={(e:any)=>setForm({...form,business_name:e.target.value})} />
        <Input placeholder="Email" value={form.email} onChange={(e:any)=>setForm({...form,email:e.target.value})} />
        <Input placeholder="Country" value={form.country} onChange={(e:any)=>setForm({...form,country:e.target.value})} />
        <Select value={form.sanctions_status} onChange={(e:any)=>setForm({...form,sanctions_status:e.target.value})}><option>NOT_SCREENED</option><option>CLEAR</option><option>MATCH_REVIEW</option><option>CONFIRMED_MATCH</option></Select>
        <label className="text-sm flex items-center gap-2"><input type="checkbox" checked={form.is_pep} onChange={e=>setForm({...form,is_pep:e.target.checked})} /> PEP (review flag)</label>
        <div className="md:col-span-3 flex justify-end"><Btn type="submit">Create (synthetic record)</Btn></div>
      </form>}
      <div className="bg-white border border-slate-200 rounded-xl p-4 mb-4 flex gap-3 flex-wrap">
        <div className="w-72"><Input placeholder="Search customer..." value={q} onChange={(e:any)=>setQ(e.target.value)} /></div>
        <div className="w-48"><Select value={risk} onChange={(e:any)=>setRisk(e.target.value)}><option value="">All risk levels</option><option>LOW</option><option>MEDIUM</option><option>HIGH</option><option>CRITICAL</option></Select></div>
        <Btn kind="secondary" onClick={load}>Search</Btn>
      </div>
      <Table headers={['Customer ID','Name','Type','Country','KYC','Risk','PEP','Sanctions','']}>
        {rows.map((c:any)=> (
          <tr key={c.id} className="hover:bg-slate-50">
            <td className="px-4 py-3 font-mono text-xs">{c.customer_id}</td>
            <td className="px-4 py-3 font-medium text-slate-800">{c.display_name}</td>
            <td className="px-4 py-3">{c.customer_type}</td>
            <td className="px-4 py-3">{c.country || '-'}</td>
            <td className="px-4 py-3"><Badge text={c.kyc_record?.status || 'N/A'} tone={c.kyc_record?.status==='VERIFIED'?'green':c.kyc_record?.status==='REJECTED'?'red':'amber'} /></td>
            <td className="px-4 py-3"><Badge text={c.risk_profile?.risk_level || 'N/A'} tone={riskTone(c.risk_profile?.risk_level) as any} /></td>
            <td className="px-4 py-3">{c.is_pep ? <Badge text="PEP" tone="amber" /> : <span className="text-slate-400">No</span>}</td>
            <td className="px-4 py-3"><Badge text={c.sanctions_status} tone={c.sanctions_status==='CLEAR'?'green':c.sanctions_status==='NOT_SCREENED'?'slate':'red'} /></td>
            <td className="px-4 py-3 text-right"><Link to={`/customers/${c.id}`} className="text-navy-800 hover:underline font-medium">View</Link></td>
          </tr>
        ))}
        {rows.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={9}>No customers found.</td></tr>}
      </Table>
    </div>
  );
}
