import { useState } from 'react';
import Link from 'next/link';
import { login } from '../utils/auth';
import { useRouter } from 'next/router';

export default function LoginPage(){
  const [email,setEmail]=useState('');
  const [password,setPassword]=useState('');
  const [status,setStatus]=useState(null);
  const router = useRouter();
  const handleLogin = async (e)=>{
    e.preventDefault();
    try{
      await login(email,password);
      setStatus('✅ Logged in');
      router.push('/dashboard');
    }catch(err){
      console.error(err);
      const msg = err.detail || (err.message?err.message:'Login failed');
      setStatus('❌ '+msg);
    }
  }
  return (
    <div style={{padding:20}}>
      <h1>Login</h1>
      <form onSubmit={handleLogin}>
        <input placeholder='email' value={email} onChange={e=>setEmail(e.target.value)} /> <br/>
        <input placeholder='password' type='password' value={password} onChange={e=>setPassword(e.target.value)} /> <br/>
        <button type='submit'>Login</button>
      </form>
      <p><Link href='/forgot-password'>Forgot Password?</Link> | <Link href='/register'>Register</Link></p>
      {status && <p>{status}</p>}
    </div>
  )
}
