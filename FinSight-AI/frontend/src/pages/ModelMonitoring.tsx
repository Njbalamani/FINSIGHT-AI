import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader, Table, Btn, Badge } from '../components/ui';

export default function ModelMonitoring() {
  const [versions, setVersions] = useState<any[]>([]);
  const [active, setActive] = useState<any>(null);
  const [msg, setMsg] = useState('');
  const load = async () => {
    const v = await api.get('/ml/versions/'); setVersions(v.data.results || v.data);
    try { const a = await api.get('/ml/predictions/active_model/'); setActive(a.data); } catch { setActive(null); }
  };
  useEffect(()=>{ load(); }, []);
  const train = async (model_type:string) => {
    setMsg('Training model on synthetic demo dataset...');
    try { await api.post('/ml/models/train/', { model_type }); setMsg(`Training complete (${model_type}).`); load(); }
    catch(e:any){ setMsg(e?.response?.data?.detail || 'Training failed.'); }
  };
  const activate = async (id:number) => { await api.post(`/ml/versions/${id}/activate/`); load(); };
  return (
    <div>
      <PageHeader title="Model Monitoring" subtitle="Model versions, measured metrics on synthetic holdout data, and active model selection." right={<div className="flex gap-2"><Btn kind="secondary" onClick={()=>train('ISOLATION_FOREST')}>Train Isolation Forest</Btn><Btn kind="secondary" onClick={()=>train('RANDOM_FOREST')}>Train Random Forest</Btn></div>} />
      {msg && <div className="mb-4 text-sm bg-slate-50 border border-slate-200 rounded px-3 py-2">{msg}</div>}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-panel mb-6">
        <h3 className="font-medium text-navy-900 mb-2">Active Model</h3>
        {active ? <div className="text-sm text-slate-700 grid grid-cols-2 md:grid-cols-4 gap-3">
          <div><div className="text-slate-500 text-xs">Name</div>{active.model_name}</div>
          <div><div className="text-slate-500 text-xs">Type</div>{active.model_type}</div>
          <div><div className="text-slate-500 text-xs">Version</div>{active.version}</div>
          <div><div className="text-slate-500 text-xs">Trained</div>{active.trained_at ? new Date(active.trained_at).toLocaleString() : '-'}</div>
          <div><div className="text-slate-500 text-xs">Precision</div>{active.metrics?.precision ?? 'n/a'}</div>
          <div><div className="text-slate-500 text-xs">Recall</div>{active.metrics?.recall ?? 'n/a'}</div>
          <div><div className="text-slate-500 text-xs">F1</div>{active.metrics?.f1_score ?? 'n/a'}</div>
          <div><div className="text-slate-500 text-xs">ROC-AUC</div>{active.metrics?.roc_auc ?? 'n/a'}</div>
          <div className="md:col-span-4 text-xs text-amber-700 bg-amber-50 border border-amber-100 rounded p-2">Training data label: {active.training_data_label}. Metrics are measured on a synthetic holdout set; do not treat as production performance.</div>
        </div> : <div className="text-sm text-slate-500">No active model.</div>}
      </div>
      <Table headers={['Model','Type','Version','Active','Precision','Recall','F1','ROC-AUC','Trained At','Action']}>
        {versions.map((v:any)=>(
          <tr key={v.id}>
            <td className="px-4 py-3">{v.model_name}</td>
            <td className="px-4 py-3 text-xs">{v.model_type}</td>
            <td className="px-4 py-3 font-mono text-xs">{v.version}</td>
            <td className="px-4 py-3">{v.is_active ? <Badge text="Active" tone="green"/> : <Badge text="No" tone="slate"/>}</td>
            <td className="px-4 py-3">{v.metrics?.precision ?? '-'}</td>
            <td className="px-4 py-3">{v.metrics?.recall ?? '-'}</td>
            <td className="px-4 py-3">{v.metrics?.f1_score ?? '-'}</td>
            <td className="px-4 py-3">{v.metrics?.roc_auc ?? '-'}</td>
            <td className="px-4 py-3 text-xs">{v.trained_at ? new Date(v.trained_at).toLocaleString() : '-'}</td>
            <td className="px-4 py-3">{!v.is_active && <Btn kind="secondary" onClick={()=>activate(v.id)}>Activate</Btn>}</td>
          </tr>
        ))}
        {versions.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={10}>No model versions.</td></tr>}
      </Table>
    </div>
  );
}
