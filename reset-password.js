import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
export default function Reset(){
  const router = useRouter(); const { token } = router.query;
  const [pw,setPw]=useState(''); const [status,setStatus]=useState(null);
  const handle = async (e)=>{ e.preventDefault(); try{ const res = await fetch('http://localhost:8000/api/auth/reset-password',{method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({token, new_password: pw})}); if(res.ok){ setStatus('Password reset ok'); setTimeout(()=>router.push('/login'),1500); } else { const err = await res.json(); setStatus('❌ '+err.detail); } }catch(e){ setStatus('❌ Network'); }}
  if(!token) return <div style={{padding:20}}>Missing token</div>
  return (<div style={{padding:20}}><h1>Reset Password</h1><form onSubmit={handle}><input placeholder='new password' value={pw} onChange={e=>setPw(e.target.value)} /><br/><button type='submit'>Reset</button></form>{status && <p>{status}</p>}</div>)
}
