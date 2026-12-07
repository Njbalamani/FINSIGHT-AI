import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader, Table, Badge, Btn, riskTone } from '../components/ui';

export default function MLAnomalies() {
  const [preds, setPreds] = useState<any[]>([]);
  const [selected, setSelected] = useState<any>(null);
  const load = () => api.get('/ml/predictions/').then(r=>setPreds(r.data.results || r.data));
  useEffect(()=>{ load(); }, []);
  return (
    <div>
      <PageHeader title="AI Anomaly Detection" subtitle="ML-based anomaly scores with explainability. Scores are risk indicators for investigation, not proof of wrongdoing." right={<Btn kind="secondary" onClick={load}>Refresh</Btn>} />
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="xl:col-span-2">
          <Table headers={['Time','Transaction','Customer','Model','Score','Anomaly','Risk','Action']}>
            {preds.map((p:any)=>(
              <tr key={p.id} className={selected?.id===p.id?'bg-slate-50':''}>
                <td className="px-4 py-3 text-xs">{new Date(p.predicted_at).toLocaleString()}</td>
                <td className="px-4 py-3 font-mono text-xs">{p.transaction_id_str || p.transaction}</td>
                <td className="px-4 py-3">{p.customer_name || '-'}</td>
                <td className="px-4 py-3 text-xs">{p.model_name} {p.model_version_str}</td>
                <td className="px-4 py-3 font-medium">{Number(p.anomaly_score).toFixed(2)}</td>
                <td className="px-4 py-3">{p.is_anomaly ? <Badge text="Anomaly" tone="red"/> : <Badge text="Normal" tone="green"/>}</td>
                <td className="px-4 py-3"><Badge text={p.risk_category} tone={riskTone(p.risk_category) as any} /></td>
                <td className="px-4 py-3"><Btn kind="secondary" onClick={()=>setSelected(p)}>Explain</Btn></td>
              </tr>
            ))}
            {preds.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={8}>No predictions yet. Run monitoring on transactions or score from API.</td></tr>}
          </Table>
        </div>
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-panel">
          <h3 className="font-medium text-navy-900 mb-3">Explainability</h3>
          {!selected && <div className="text-sm text-slate-500">Select a prediction to see contributing factors.</div>}
          {selected && (
            <div className="space-y-3 text-sm">
              <div><span className="text-slate-500">Transaction:</span> <span className="font-mono">{selected.transaction_id_str}</span></div>
              <div><span className="text-slate-500">Score:</span> <span className="font-semibold">{Number(selected.anomaly_score).toFixed(2)}</span> ({selected.risk_category})</div>
              <div><span className="text-slate-500">Method:</span> {selected.explanation?.method || 'n/a'}</div>
              <div><span className="text-slate-500">Summary:</span> {selected.explanation?.summary || 'n/a'}</div>
              <div className="pt-2 border-t border-slate-100">
                <div className="text-xs font-medium text-slate-500 mb-2">TOP FEATURES</div>
                {(selected.explanation?.top_features || []).map((f:any, i:number)=> (
                  <div key={i} className="flex justify-between gap-3 py-1 border-b border-slate-50 last:border-0">
                    <span className="text-slate-700">{f.feature}</span>
                    <span className="font-mono text-xs text-slate-500">val={f.value} {f.shap_value!==undefined?`shap=${f.shap_value}`:f.contribution!==undefined?`contrib=${f.contribution}`:''}</span>
                  </div>
                ))}
              </div>
              <div className="text-xs text-amber-700 bg-amber-50 border border-amber-100 rounded p-2">Model output is an investigation aid. It does not determine legal or criminal conclusions.</div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
