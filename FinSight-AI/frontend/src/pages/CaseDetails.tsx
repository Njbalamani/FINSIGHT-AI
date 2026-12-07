import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import api from '../api/client';
import { PageHeader, Btn, Input, Select, Table } from '../components/ui';

export default function CaseDetails() {
  const { id } = useParams();
  const [c, setC] = useState<any>(null);
  const [note, setNote] = useState('');
  const [users, setUsers] = useState<any[]>([]);
  const [assignTo, setAssignTo] = useState('');
  const [status, setStatus] = useState('UNDER_INVESTIGATION');
  const [statusNote, setStatusNote] = useState('');
  const [file, setFile] = useState<File|null>(null);
  const [msg, setMsg] = useState('');
  const load = async () => { const r = await api.get(`/cases/cases/${id}/`); setC(r.data); };
  useEffect(()=>{ load(); api.get('/auth/users/').then(r=>setUsers(r.data.results||r.data)).catch(()=>{}); }, [id]);
  const addNote = async () => { if(!note.trim()) return; await api.post(`/cases/cases/${id}/add_note/`, { content: note, is_internal: true }); setNote(''); load(); };
  const assign = async () => { if(!assignTo) return; await api.post(`/cases/cases/${id}/assign/`, { assigned_to: Number(assignTo), note: 'Assigned via UI' }); load(); };
  const updateStatus = async () => { await api.post(`/cases/cases/${id}/update_status/`, { status, note: statusNote }); setStatusNote(''); load(); };
  const upload = async () => {
    if (!file) return;
    const fd = new FormData(); fd.append('file', file); fd.append('description', 'Evidence uploaded via UI');
    try { await api.post(`/cases/cases/${id}/add_evidence/`, fd, { headers:{'Content-Type':'multipart/form-data'} }); setFile(null); setMsg('Evidence uploaded.'); load(); }
    catch(e:any){ setMsg(e?.response?.data?.detail || 'Upload failed.'); }
  };
  if (!c) return <div className="text-slate-500">Loading...</div>;
  return (
    <div>
      <PageHeader title={`${c.case_id}: ${c.title}`} subtitle={`Status: ${c.status} • Priority: ${c.priority}`} />
      {msg && <div className="mb-4 text-sm bg-slate-50 border border-slate-200 rounded px-3 py-2">{msg}</div>}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="xl:col-span-2 space-y-6">
          <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-panel">
            <h3 className="font-medium text-navy-900 mb-3">Case Summary</h3>
            <div className="grid grid-cols-2 gap-y-2 text-sm">
              <div className="text-slate-500">Customer</div><div>{c.customer_name || '-'}</div>
              <div className="text-slate-500">Assigned to</div><div>{c.assigned_to_name || '-'}</div>
              <div className="text-slate-500">Alert</div><div>{c.alert_title || '-'}</div>
              <div className="text-slate-500">Created by</div><div>{c.created_by_name || '-'}</div>
              <div className="text-slate-500">Description</div><div>{c.description || '-'}</div>
            </div>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-panel">
            <h3 className="font-medium text-navy-900 mb-3">Investigation Notes</h3>
            <div className="space-y-3 mb-4">
              {(c.notes||[]).map((n:any)=><div key={n.id} className="border border-slate-100 rounded p-3"><div className="text-xs text-slate-500 mb-1">{n.author_name || 'User'} • {new Date(n.created_at).toLocaleString()}</div><div className="text-sm text-slate-700 whitespace-pre-wrap">{n.content}</div></div>)}
              {(c.notes||[]).length===0 && <div className="text-sm text-slate-500">No notes yet.</div>}
            </div>
            <textarea value={note} onChange={e=>setNote(e.target.value)} className="w-full border border-slate-300 rounded-md px-3 py-2 text-sm min-h-24" placeholder="Add investigation note..." />
            <div className="mt-2 flex justify-end"><Btn onClick={addNote}>Add Note</Btn></div>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-panel">
            <h3 className="font-medium text-navy-900 mb-3">Related Transactions</h3>
            <Table headers={['Transaction ID','Amount','Timestamp','Note']}>
              {(c.case_transactions||[]).map((ct:any)=><tr key={ct.id}><td className="px-4 py-3 font-mono text-xs">{ct.transaction_id_str}</td><td className="px-4 py-3">{ct.amount}</td><td className="px-4 py-3 text-xs">{ct.timestamp ? new Date(ct.timestamp).toLocaleString() : '-'}</td><td className="px-4 py-3">{ct.note || '-'}</td></tr>)}
              {(c.case_transactions||[]).length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={4}>No linked transactions.</td></tr>}
            </Table>
          </div>
        </div>

        <div className="space-y-6">
          <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-panel space-y-3">
            <h3 className="font-medium text-navy-900">Workflow Actions</h3>
            <div>
              <label className="text-xs text-slate-500">Assign to user</label>
              <Select value={assignTo} onChange={(e:any)=>setAssignTo(e.target.value)}>
                <option value="">Select user...</option>
                {users.map((u:any)=><option key={u.id} value={u.id}>{u.username} ({u.role?.name || 'no role'})</option>)}
              </Select>
              <div className="mt-2"><Btn kind="secondary" onClick={assign}>Assign</Btn></div>
            </div>
            <div className="pt-3 border-t">
              <label className="text-xs text-slate-500">Update status</label>
              <Select value={status} onChange={(e:any)=>setStatus(e.target.value)}>{['NEW','ASSIGNED','UNDER_INVESTIGATION','ESCALATED','AWAITING_REVIEW','CLOSED','FALSE_POSITIVE'].map(s=><option key={s}>{s}</option>)}</Select>
              <div className="mt-2"><Input placeholder="Status note / decision" value={statusNote} onChange={(e:any)=>setStatusNote(e.target.value)} /></div>
              <div className="mt-2"><Btn onClick={updateStatus}>Update Status</Btn></div>
            </div>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-panel">
            <h3 className="font-medium text-navy-900 mb-3">Evidence</h3>
            <div className="space-y-2 mb-3">
              {(c.evidence||[]).map((e:any)=><div key={e.id} className="text-sm border-b border-slate-50 pb-2"><a className="text-navy-800 hover:underline" href={e.file} target="_blank">{e.original_name}</a><div className="text-xs text-slate-500">{e.uploaded_by_name || 'user'} • {new Date(e.created_at).toLocaleString()}</div></div>)}
              {(c.evidence||[]).length===0 && <div className="text-sm text-slate-500">No evidence files.</div>}
            </div>
            <input type="file" onChange={e=>setFile(e.target.files?.[0]||null)} className="block text-sm mb-2" />
            <Btn kind="secondary" onClick={upload} disabled={!file}>Upload Evidence</Btn>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-panel">
            <h3 className="font-medium text-navy-900 mb-3">Status History</h3>
            <div className="space-y-2 text-sm">
              {(c.status_history||[]).map((h:any)=><div key={h.id} className="border-b border-slate-50 pb-2"><div className="font-medium text-slate-700">{h.previous_status || '—'} → {h.new_status}</div><div className="text-xs text-slate-500">{h.changed_by_name || 'system'} • {new Date(h.created_at).toLocaleString()}</div>{h.note && <div className="text-xs text-slate-600">{h.note}</div>}</div>)}
              {(c.status_history||[]).length===0 && <div className="text-slate-500">No status changes recorded yet.</div>}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

