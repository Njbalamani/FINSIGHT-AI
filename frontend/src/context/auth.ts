import { createContext, useContext } from 'react';

export type User = { id:number; username:string; email:string; first_name:string; last_name:string; role?: {id:number; name:string} | null; };
export type AuthCtx = { user: User | null; login: (u:string,p:string)=>Promise<void>; logout: ()=>void; };
export const AuthContext = createContext<AuthCtx>({ user:null, login: async()=>{}, logout: ()=>{} });
export const useAuth = () => useContext(AuthContext);
