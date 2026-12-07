import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader, Table, Badge, Btn, riskTone } from '../components/ui';

export default function RiskAssessment() {
  const [profiles, setProfiles] = useState<any[]>([]);
  const [assessments, setAssessments] = useState<any[]>([]);
  const load = async () => {
    const [p,a] = await Promise.all([api.get('/customers/risk-profiles/'), api.get('/monitoring/risk-assessments/')]);
    setProfiles(p.data.results || p.data); setAssessments(a.data.results || a.data);
  };
  useEffect(()=>{ load(); }, []);

  return (
    <div>
      <PageHeader title="Risk Assessment" subtitle="Customer risk scoring based on KYC, alerts, rule hits, behavior, and counterparty indicators. Configurable weights are defined in backend service." right={<Btn kind="secondary" onClick={load}>Refresh</Btn>} />
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div>
          <h3 className="font-medium text-navy-900 mb-3">Current Risk Profiles</h3>
          <Table headers={['Customer','Level','Score','Manual Override','Last Assessed','Reasons']}>
            {profiles.map((p:any)=>(
              <tr key={p.id}>
                <td className="px-4 py-3">{p.customer_name || p.customer}</td>
                <td className="px-4 py-3"><Badge text={p.risk_level} tone={riskTone(p.risk_level) as any} /></td>
                <td className="px-4 py-3 font-medium">{p.risk_score}</td>
                <td className="px-4 py-3">{p.manual_override ? 'Yes' : 'No'}</td>
                <td className="px-4 py-3 text-xs">{p.last_assessed_at ? new Date(p.last_assessed_at).toLocaleString() : '-'}</td>
                <td className="px-4 py-3 text-xs text-slate-600 max-w-xs truncate" title={(p.reason_summary||[]).join('; ')}>{(p.reason_summary||[]).slice(0,2).join('; ') || '-'}</td>
              </tr>
            ))}
            {profiles.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={6}>No profiles.</td></tr>}
          </Table>
        </div>
        <div>
          <h3 className="font-medium text-navy-900 mb-3">Assessment History</h3>
          <Table headers={['Time','Customer','Level','Score','Factors']}>
            {assessments.slice(0,20).map((a:any)=>(
              <tr key={a.id}>
                <td className="px-4 py-3 text-xs">{new Date(a.created_at).toLocaleString()}</td>
                <td className="px-4 py-3">{a.customer_name || a.customer}</td>
                <td className="px-4 py-3"><Badge text={a.risk_level} tone={riskTone(a.risk_level) as any} /></td>
                <td className="px-4 py-3">{a.risk_score}</td>
                <td className="px-4 py-3 text-xs text-slate-600 max-w-xs truncate" title={(a.factors||[]).join('; ')}>{(a.factors||[]).slice(0,2).join('; ')}</td>
              </tr>
            ))}
            {assessments.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={5}>No assessments.</td></tr>}
          </Table>
        </div>
      </div>
    </div>
  );
}

