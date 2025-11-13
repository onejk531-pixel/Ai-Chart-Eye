import Link from 'next/link';
import { getAccessToken, logout } from '../utils/auth';
export default function NavBar(){
  const logged = typeof window !== 'undefined' && !!localStorage.getItem('access_token');
  return (<nav style={{padding:12, background:'#111', color:'#fff'}}><Link href='/' style={{marginRight:12}}>Home</Link>{logged? <a href='#' onClick={()=>{logout(); window.location='/login'}} style={{marginLeft:12}}>Logout</a> : <><Link href='/login' style={{marginLeft:12}}>Login</Link><Link href='/register' style={{marginLeft:12}}>Register</Link></>}</nav>);
}
