import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader, Table, Badge, Btn, Input, Select } from '../components/ui';

export default function Transactions() {
  const [rows, setRows] = useState<any[]>([]);
  const [q, setQ] = useState('');
  const [susp, setSusp] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [msg, setMsg] = useState('');
  const load = () => api.get('/transactions/transactions/', { params: { search: q || undefined, is_suspicious: susp || undefined } }).then(r=>setRows(r.data.results || r.data));
  useEffect(()=>{ load(); }, [susp]);
  const monitor = async (id:number) => { await api.post(`/transactions/transactions/${id}/monitor/`); load(); };
  const importCsv = async () => {
    if (!file) return;
    const fd = new FormData(); fd.append('file', file);
    const r = await api.post('/transactions/transactions/import_csv/', fd, { headers: { 'Content-Type': 'multipart/form-data' } });
    setMsg(`Imported: ${r.data.created}, duplicates skipped: ${r.data.duplicates_skipped}, errors: ${r.data.error_count}`);
    setFile(null); load();
  };
  return (
    <div>
      <PageHeader title="Transaction Explorer" subtitle="Ingest, search, and monitor transactions. Monitoring runs rule engine + ML scoring and updates risk profiles." />
      <div className="bg-white border border-slate-200 rounded-xl p-4 mb-4 flex gap-3 flex-wrap items-end">
        <div className="w-72"><label className="text-xs text-slate-500">Search</label><Input value={q} onChange={(e:any)=>setQ(e.target.value)} placeholder="Transaction ID / ref / customer..." /></div>
        <div className="w-48"><label className="text-xs text-slate-500">Suspicious</label><Select value={susp} onChange={(e:any)=>setSusp(e.target.value)}><option value="">All</option><option value="true">Suspicious only</option><option value="false">Non-suspicious</option></Select></div>
        <Btn kind="secondary" onClick={load}>Search</Btn>
        <div className="ml-auto flex gap-2 items-end">
          <div><label className="text-xs text-slate-500">Bulk CSV import</label><input type="file" accept=".csv" onChange={e=>setFile(e.target.files?.[0]||null)} className="block text-sm" /></div>
          <Btn onClick={importCsv} disabled={!file}>Upload CSV</Btn>
        </div>
      </div>
      {msg && <div className="mb-4 text-sm bg-emerald-50 text-emerald-800 border border-emerald-200 rounded px-3 py-2">{msg}</div>}
      <Table headers={['Txn ID','Time','Sender','Receiver','Amount','Type','Channel','Flags','Action']}>
        {rows.map((t:any)=>(
          <tr key={t.id}>
            <td className="px-4 py-3 font-mono text-xs">{t.transaction_id}</td>
            <td className="px-4 py-3 text-xs">{new Date(t.timestamp).toLocaleString()}</td>
            <td className="px-4 py-3">{t.sender_name || '-'}</td>
            <td className="px-4 py-3">{t.receiver_name || '-'}</td>
            <td className="px-4 py-3 font-medium">{t.currency} {t.amount}</td>
            <td className="px-4 py-3">{t.transaction_type}</td>
            <td className="px-4 py-3">{t.channel}</td>
            <td className="px-4 py-3 space-x-1">{t.is_monitored ? <Badge text="Monitored" tone="blue"/> : <Badge text="New" tone="slate"/>}{t.is_suspicious && <Badge text="Suspicious" tone="red"/>}</td>
            <td className="px-4 py-3"><Btn kind="secondary" onClick={()=>monitor(t.id)}>Run Monitoring</Btn></td>
          </tr>
        ))}
        {rows.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={9}>No transactions found.</td></tr>}
      </Table>
    </div>
  );
}
