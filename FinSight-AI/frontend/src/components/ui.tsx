export function StatCard({ label, value, sub }: { label:string; value: React.ReactNode; sub?:string }) {
  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-panel p-5">
      <div className="text-sm text-slate-500">{label}</div>
      <div className="mt-2 text-2xl font-semibold text-navy-900">{value}</div>
      {sub && <div className="mt-1 text-xs text-slate-500">{sub}</div>}
    </div>
  );
}
export function PageHeader({ title, subtitle, right }: { title:string; subtitle?:string; right?:React.ReactNode }) {
  return (
    <div className="flex items-start justify-between gap-4 mb-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-900">{title}</h1>
        {subtitle && <p className="text-sm text-slate-500 mt-1">{subtitle}</p>}
      </div>
      {right}
    </div>
  );
}
export function Badge({ text, tone='slate' }: { text:string; tone?: 'slate'|'green'|'amber'|'red'|'blue' }) {
  const map:any = { slate:'bg-slate-100 text-slate-700', green:'bg-emerald-50 text-emerald-700', amber:'bg-amber-50 text-amber-700', red:'bg-red-50 text-red-700', blue:'bg-blue-50 text-blue-700' };
  return <span className={`inline-flex px-2 py-0.5 rounded text-xs font-medium ${map[tone]||map.slate}`}>{text}</span>;
}
export function riskTone(level?:string){ if(!level) return 'slate'; const l=level.toUpperCase(); if(l==='CRITICAL'||l==='HIGH') return 'red'; if(l==='MEDIUM') return 'amber'; return 'green'; }
export function Table({ headers, children }: { headers:string[]; children: React.ReactNode }) {
  return <div className="overflow-auto bg-white border border-slate-200 rounded-xl shadow-panel"><table className="min-w-full text-sm"><thead className="bg-slate-50 text-slate-600"><tr>{headers.map(h=><th key={h} className="text-left px-4 py-3 font-medium border-b border-slate-200">{h}</th>)}</tr></thead><tbody className="divide-y divide-slate-100">{children}</tbody></table></div>;
}
export function Btn({ children, onClick, kind='primary', type='button', disabled=false }: any) {
  const cls = kind==='primary' ? 'bg-navy-900 text-white hover:bg-navy-800' : kind==='danger' ? 'bg-red-600 text-white hover:bg-red-700' : 'bg-white border border-slate-300 text-slate-700 hover:bg-slate-50';
  return <button type={type} disabled={disabled} onClick={onClick} className={`px-3 py-2 rounded-md text-sm font-medium disabled:opacity-50 ${cls}`}>{children}</button>;
}
export function Input(props: any){ return <input {...props} className={`border border-slate-300 rounded-md px-3 py-2 text-sm w-full focus:outline-none focus:ring-2 focus:ring-navy-700/20 ${props.className||''}`} /> }
export function Select(props: any){ return <select {...props} className={`border border-slate-300 rounded-md px-3 py-2 text-sm w-full bg-white ${props.className||''}`} /> }
