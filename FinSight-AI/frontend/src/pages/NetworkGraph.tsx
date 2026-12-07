import { useEffect, useMemo, useState } from 'react';
import api from '../api/client';
import { PageHeader, Btn, Input, Badge } from '../components/ui';

type GNode = { id:string; label:string; type:string; x?:number; y?:number };

function layout(nodes:GNode[]) {
  // simple deterministic circular layout
  const n = nodes.length || 1;
  const cx = 450, cy = 280, r = Math.max(120, Math.min(240, n*18));
  return nodes.map((node, i) => {
    const a = (2*Math.PI*i)/n;
    return { ...node, x: cx + r*Math.cos(a), y: cy + r*Math.sin(a) };
  });
}

export default function NetworkGraph() {
  const [customerId, setCustomerId] = useState('');
  const [graph, setGraph] = useState<any>(null);
  const [selected, setSelected] = useState<any>(null);
  const [err, setErr] = useState('');
  const load = async () => {
    setErr('');
    try {
      const r = await api.get('/transactions/graph/', { params: { customer_id: customerId || undefined, depth: 2 } });
      setGraph(r.data);
    } catch (e:any) { setErr(e?.response?.data?.detail || 'Failed to load graph'); }
  };
  useEffect(()=>{ load(); }, []);
  const nodes = useMemo(()=> layout((graph?.nodes || []) as GNode[]), [graph]);
  const nodeMap = useMemo(()=> Object.fromEntries(nodes.map((n:any)=>[n.id,n])), [nodes]);
  const edges = graph?.edges || [];
  return (
    <div>
      <PageHeader title="Transaction Network Graph" subtitle="Sender/receiver relationships, repeated counterparties, circular flows, and suspicious clusters (from real transaction data)." />
      <div className="bg-white border border-slate-200 rounded-xl p-4 mb-4 flex gap-3 items-end">
        <div className="w-64"><label className="text-xs text-slate-500">Focus customer ID (optional)</label><Input value={customerId} onChange={(e:any)=>setCustomerId(e.target.value)} placeholder="e.g. 1" /></div>
        <Btn onClick={load}>Load Graph</Btn>
        {graph && <div className="text-sm text-slate-600 ml-auto">Nodes: {graph.stats?.node_count} • Edges: {graph.stats?.edge_count} • Cycles: {graph.stats?.cycle_count}</div>}
      </div>
      {err && <div className="text-red-600 mb-4">{err}</div>}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="xl:col-span-2 bg-white border border-slate-200 rounded-xl shadow-panel p-4 overflow-auto">
          <svg width="900" height="560" className="bg-slate-50 rounded-lg border border-slate-100">
            <defs>
              <marker id="arrow" markerWidth="10" markerHeight="10" refX="18" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#64748b" /></marker>
            </defs>
            {edges.map((e:any, i:number) => {
              const s = nodeMap[e.source]; const t = nodeMap[e.target];
              if (!s || !t) return null;
              const risky = (e.suspicious||0) > 0 || (e.count||0) >= 3;
              return <g key={i} onClick={()=>setSelected({type:'edge', ...e})} className="cursor-pointer">
                <line x1={s.x} y1={s.y} x2={t.x} y2={t.y} stroke={risky?'#dc2626':'#64748b'} strokeWidth={Math.min(5, 1 + (e.count||1)*0.5)} markerEnd="url(#arrow)" opacity={0.8} />
              </g>;
            })}
            {nodes.map((n:any) => {
              const suspicious = (graph?.suspicious_nodes||[]).some((x:any)=>x.node===n.id);
              return <g key={n.id} onClick={()=>setSelected({type:'node', ...n})} className="cursor-pointer">
                <circle cx={n.x} cy={n.y} r={22} fill={suspicious ? '#fee2e2' : n.type==='customer' ? '#dbeafe' : '#e2e8f0'} stroke={suspicious ? '#dc2626' : '#19305f'} strokeWidth={2} />
                <text x={n.x} y={n.y+4} textAnchor="middle" fontSize="9" fill="#0f172a">{(n.label||n.id).slice(0,10)}</text>
              </g>;
            })}
          </svg>
          <div className="text-xs text-slate-500 mt-2">Click nodes/edges for details. Red indicates suspicious/repeated connections.</div>
        </div>
        <div className="bg-white border border-slate-200 rounded-xl shadow-panel p-5">
          <h3 className="font-medium text-navy-900 mb-3">Details</h3>
          {!selected && <div className="text-sm text-slate-500">Select a node or edge.</div>}
          {selected?.type==='node' && (
            <div className="text-sm space-y-2">
              <div><span className="text-slate-500">Node:</span> {selected.id}</div>
              <div><span className="text-slate-500">Label:</span> {selected.label}</div>
              <div><span className="text-slate-500">Type:</span> {selected.type}</div>
              <div className="pt-2 border-t"><div className="text-xs font-medium text-slate-500 mb-2">FLAGS</div>
                {(graph?.suspicious_nodes||[]).filter((x:any)=>x.node===selected.id).map((x:any,i:number)=><div key={i} className="mb-1"><Badge text={x.reason} tone="red"/></div>)}
                {(graph?.suspicious_nodes||[]).filter((x:any)=>x.node===selected.id).length===0 && <div className="text-slate-500">No node-level flags.</div>}
              </div>
            </div>
          )}
          {selected?.type==='edge' && (
            <div className="text-sm space-y-2">
              <div><span className="text-slate-500">From:</span> {selected.source}</div>
              <div><span className="text-slate-500">To:</span> {selected.target}</div>
              <div><span className="text-slate-500">Txn count:</span> {selected.count}</div>
              <div><span className="text-slate-500">Total amount:</span> {selected.total}</div>
              <div><span className="text-slate-500">Suspicious txns:</span> {selected.suspicious}</div>
              <div className="pt-2 border-t">
                <div className="text-xs font-medium text-slate-500 mb-2">TRANSACTIONS</div>
                {(selected.txns||[]).map((t:any)=><div key={t.id} className="text-xs py-1 border-b border-slate-50">{t.transaction_id} • {t.amount} • {t.suspicious?'suspicious':'ok'}</div>)}
              </div>
            </div>
          )}
          <div className="mt-6 pt-4 border-t">
            <div className="text-xs font-medium text-slate-500 mb-2">DETECTED CYCLES</div>
            {(graph?.cycles||[]).length===0 && <div className="text-sm text-slate-500">No simple cycles detected in current graph.</div>}
            {(graph?.cycles||[]).slice(0,8).map((c:any,i:number)=><div key={i} className="text-xs text-slate-700 mb-1">{c.join(' → ')}</div>)}
          </div>
        </div>
      </div>
    </div>
  );
}


