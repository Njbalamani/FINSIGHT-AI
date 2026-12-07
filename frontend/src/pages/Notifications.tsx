import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader, Table, Btn, Badge } from '../components/ui';

export default function Notifications() {
  const [rows, setRows] = useState<any[]>([]);
  const load = () => api.get('/core/notifications/').then(r=>setRows(r.data.results || r.data));
  useEffect(()=>{ load(); }, []);
  const markRead = async (id:number) => { await api.post(`/core/notifications/${id}/mark_read/`); load(); };
  const markAll = async () => { await api.post('/core/notifications/mark_all_read/'); load(); };
  return (
    <div>
      <PageHeader title="Notifications" subtitle="In-app compliance notifications (alerts, case/rule events)." right={<Btn kind="secondary" onClick={markAll}>Mark all read</Btn>} />
      <Table headers={['Time','Severity','Title','Message','Status','Action']}>
        {rows.map((n:any)=>(<tr key={n.id}><td className="px-4 py-3 text-xs">{new Date(n.created_at).toLocaleString()}</td><td className="px-4 py-3"><Badge text={n.severity} tone={n.severity==='CRITICAL'?'red':n.severity==='WARNING'?'amber':'blue'} /></td><td className="px-4 py-3 font-medium">{n.title}</td><td className="px-4 py-3 text-sm text-slate-600">{n.message}</td><td className="px-4 py-3">{n.is_read ? 'Read':'Unread'}</td><td className="px-4 py-3">{!n.is_read && <Btn kind="secondary" onClick={()=>markRead(n.id)}>Mark read</Btn>}</td></tr>))}
        {rows.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={6}>No notifications.</td></tr>}
      </Table>
    </div>
  );
}
