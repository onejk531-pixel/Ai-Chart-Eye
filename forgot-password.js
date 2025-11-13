import { useState } from 'react';
export default function Forgot(){
  const [email,setEmail]=useState(''); const [status,setStatus]=useState(null);
  const handle = async (e)=>{ e.preventDefault(); try{ const res = await fetch('http://localhost:8000/api/auth/request-reset', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({email})}); if(res.ok){ const data = await res.json(); setStatus('Reset email sent (for demo token shown): '+(data.reset_token||'')); } else { const err = await res.json(); setStatus('❌ '+err.detail); } }catch(e){ setStatus('❌ Network error'); }}
  return (<div style={{padding:20}}><h1>Forgot Password</h1><form onSubmit={handle}><input placeholder='email' value={email} onChange={e=>setEmail(e.target.value)} /><br/><button type='submit'>Send Reset Link</button></form>{status && <p>{status}</p>}</div>)
}
