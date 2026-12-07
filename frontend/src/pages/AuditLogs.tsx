import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader, Table } from '../components/ui';

export default function AuditLogs() {
  const [rows, setRows] = useState<any[]>([]);
  const [q, setQ] = useState('');
  const load = () => api.get('/audit/logs/', { params: { search: q || undefined } }).then(r=>setRows(r.data.results || r.data)).catch(()=>setRows([]));
  useEffect(()=>{ load(); }, []);
  return (
    <div>
      <PageHeader title="Audit Logs" subtitle="System activity trail for mutating API actions. Access restricted by role." />
      <div className="bg-white border border-slate-200 rounded-xl p-4 mb-4 flex gap-3">
        <input value={q} onChange={e=>setQ(e.target.value)} placeholder="Search action/entity/user..." className="border border-slate-300 rounded-md px-3 py-2 text-sm w-80" />
        <button onClick={load} className="px-3 py-2 rounded-md text-sm bg-white border border-slate-300">Search</button>
      </div>
      <Table headers={['Time','Actor','Action','Entity','Entity ID','Description','IP']}>
        {rows.map((r:any)=>(
          <tr key={r.id}>
            <td className="px-4 py-3 text-xs">{new Date(r.created_at).toLocaleString()}</td>
            <td className="px-4 py-3">{r.actor_name || '-'}</td>
            <td className="px-4 py-3 font-mono text-xs">{r.action}</td>
            <td className="px-4 py-3 text-xs">{r.entity_type}</td>
            <td className="px-4 py-3 text-xs">{r.entity_id || '-'}</td>
            <td className="px-4 py-3 text-xs text-slate-600 max-w-md truncate" title={r.description}>{r.description}</td>
            <td className="px-4 py-3 text-xs">{r.ip_address || '-'}</td>
          </tr>
        ))}
        {rows.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={7}>No audit logs visible (or insufficient permissions).</td></tr>}
      </Table>
    </div>
  );
}
