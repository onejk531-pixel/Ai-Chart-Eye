import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';
export default function Register(){
  const [email,setEmail]=useState(''); const [password,setPassword]=useState(''); const [status,setStatus]=useState(null);
  const router = useRouter();
  const handle = async (e)=>{ e.preventDefault(); try{ const res = await fetch('http://localhost:8000/api/auth/register', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({email,password})}); if(res.ok){ setStatus('Account created'); router.push('/login'); } else { const err = await res.json(); setStatus('❌ '+err.detail); } }catch(e){ setStatus('❌ Network error'); }}
  return (<div style={{padding:20}}><h1>Register</h1><form onSubmit={handle}><input placeholder='email' value={email} onChange={e=>setEmail(e.target.value)} /><br/><input placeholder='password' value={password} type='password' onChange={e=>setPassword(e.target.value)} /><br/><button type='submit'>Register</button></form><p><Link href='/login'>Login</Link></p>{status && <p>{status}</p>}</div>)
}
