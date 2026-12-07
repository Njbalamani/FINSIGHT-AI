import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader, Table, Badge, Btn, Select } from '../components/ui';

export default function KYC() {
  const [rows, setRows] = useState<any[]>([]);
  const [status, setStatus] = useState('');
  const load = () => api.get('/customers/kyc/', { params: { status: status || undefined } }).then(r=>setRows(r.data.results || r.data));
  useEffect(()=>{ load(); }, [status]);
  const update = async (id:number, newStatus:string) => { await api.post(`/customers/kyc/${id}/update_status/`, { status: newStatus, notes: `Status changed via UI to ${newStatus}` }); load(); };
  return (
    <div>
      <PageHeader title="KYC Management" subtitle="Verification workflow, status tracking, and expiry visibility. Provider checks are interface-only in this demo." />
      <div className="bg-white border border-slate-200 rounded-xl p-4 mb-4 flex gap-3 items-center">
        <div className="w-56"><Select value={status} onChange={(e:any)=>setStatus(e.target.value)}><option value="">All statuses</option><option>PENDING</option><option>IN_REVIEW</option><option>VERIFIED</option><option>REJECTED</option><option>EXPIRED</option></Select></div>
      </div>
      <Table headers={['Customer','Customer ID','Status','Level','Verified By','Expires','Actions']}>
        {rows.map((k:any)=>(
          <tr key={k.id}>
            <td className="px-4 py-3 font-medium">{k.customer_name || k.customer}</td>
            <td className="px-4 py-3 font-mono text-xs">{k.customer?.customer_id || ''}</td>
            <td className="px-4 py-3"><Badge text={k.status} tone={k.status==='VERIFIED'?'green':k.status==='REJECTED'||k.status==='EXPIRED'?'red':'amber'} /></td>
            <td className="px-4 py-3">{k.verification_level}</td>
            <td className="px-4 py-3">{k.verified_by_name || '-'}</td>
            <td className="px-4 py-3">{k.expires_at || '-'}</td>
            <td className="px-4 py-3 flex gap-2 flex-wrap">
              <Btn kind="secondary" onClick={()=>update(k.id,'IN_REVIEW')}>Review</Btn>
              <Btn onClick={()=>update(k.id,'VERIFIED')}>Verify</Btn>
              <Btn kind="danger" onClick={()=>update(k.id,'REJECTED')}>Reject</Btn>
            </td>
          </tr>
        ))}
        {rows.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={7}>No KYC records.</td></tr>}
      </Table>
    </div>
  );
}
