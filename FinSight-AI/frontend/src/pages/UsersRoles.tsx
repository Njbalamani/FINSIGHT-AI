import { useEffect, useState } from 'react';
import api from '../api/client';
import { PageHeader, Table, Btn, Input, Select } from '../components/ui';

export default function UsersRoles() {
  const [users, setUsers] = useState<any[]>([]);
  const [roles, setRoles] = useState<any[]>([]);
  const [msg, setMsg] = useState('');
  const [form, setForm] = useState({ username:'', email:'', password:'Password123!', role_id:'', first_name:'', last_name:'' });
  const load = async () => {
    try { const [u,r] = await Promise.all([api.get('/auth/users/'), api.get('/auth/roles/')]); setUsers(u.data.results||u.data); setRoles(r.data.results||r.data); }
    catch { setMsg('Unable to load users/roles (requires Super Admin role).'); }
  };
  useEffect(()=>{ load(); }, []);
  const create = async (e:any) => {
    e.preventDefault(); setMsg('');
    try { await api.post('/auth/users/', { ...form, role_id: form.role_id ? Number(form.role_id) : null }); setForm({ username:'', email:'', password:'Password123!', role_id:'', first_name:'', last_name:'' }); load(); setMsg('User created.'); }
    catch (e:any) { setMsg('Failed to create user (check permissions/validation).'); }
  };
  return (
    <div>
      <PageHeader title="Users & Role Management" subtitle="RBAC administration for compliance platform access." />
      {msg && <div className="mb-4 text-sm bg-slate-50 border border-slate-200 rounded px-3 py-2">{msg}</div>}
      <form onSubmit={create} className="bg-white border border-slate-200 rounded-xl p-5 mb-6 grid grid-cols-1 md:grid-cols-3 gap-3">
        <Input placeholder="Username" value={form.username} onChange={(e:any)=>setForm({...form,username:e.target.value})} required />
        <Input placeholder="Email" value={form.email} onChange={(e:any)=>setForm({...form,email:e.target.value})} />
        <Input placeholder="Password" value={form.password} onChange={(e:any)=>setForm({...form,password:e.target.value})} required />
        <Input placeholder="First name" value={form.first_name} onChange={(e:any)=>setForm({...form,first_name:e.target.value})} />
        <Input placeholder="Last name" value={form.last_name} onChange={(e:any)=>setForm({...form,last_name:e.target.value})} />
        <Select value={form.role_id} onChange={(e:any)=>setForm({...form,role_id:e.target.value})}><option value="">Select role</option>{roles.map((r:any)=><option key={r.id} value={r.id}>{r.name}</option>)}</Select>
        <div className="md:col-span-3 flex justify-end"><Btn type="submit">Create User</Btn></div>
      </form>
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="xl:col-span-2">
          <Table headers={['Username','Name','Email','Role','Active','Last Login']}>
            {users.map((u:any)=>(
              <tr key={u.id}>
                <td className="px-4 py-3 font-medium">{u.username}</td>
                <td className="px-4 py-3">{[u.first_name,u.last_name].filter(Boolean).join(' ') || '-'}</td>
                <td className="px-4 py-3">{u.email || '-'}</td>
                <td className="px-4 py-3">{u.role?.name || '-'}</td>
                <td className="px-4 py-3">{u.is_active ? 'Yes' : 'No'}</td>
                <td className="px-4 py-3 text-xs">{u.last_login ? new Date(u.last_login).toLocaleString() : '-'}</td>
              </tr>
            ))}
            {users.length===0 && <tr><td className="px-4 py-6 text-slate-500" colSpan={6}>No users visible.</td></tr>}
          </Table>
        </div>
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-panel">
          <h3 className="font-medium text-navy-900 mb-3">Roles</h3>
          <div className="space-y-2 text-sm">
            {roles.map((r:any)=><div key={r.id} className="border border-slate-100 rounded px-3 py-2"><div className="font-medium">{r.name}</div><div className="text-slate-500 text-xs">{r.description || '—'}</div></div>)}
            {roles.length===0 && <div className="text-slate-500">No roles visible.</div>}
          </div>
        </div>
      </div>
    </div>
  );
}
