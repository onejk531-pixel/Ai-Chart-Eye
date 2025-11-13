/**
 * Simple auth helper using access + refresh tokens stored in localStorage.
 * - login(email, password) => stores access_token & refresh_token
 * - getAccessToken() => returns current access token
 * - refreshIfNeeded() => calls refresh endpoint and updates tokens
 * - fetchWithAuth(url, opts) => automatically refreshes on 401 and retries once
 */

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000';

export async function login(email, password){
  const res = await fetch(`${API_BASE}/api/auth/login`, {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({email, password})
  });
  if(!res.ok) throw await res.json();
  const data = await res.json();
  localStorage.setItem('access_token', data.access_token);
  localStorage.setItem('refresh_token', data.refresh_token);
  return data;
}

export function logout(){
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
}

export function getAccessToken(){
  return localStorage.getItem('access_token');
}

export async function refreshToken(){
  const refresh = localStorage.getItem('refresh_token');
  if(!refresh) return null;
  const res = await fetch(`${API_BASE}/api/auth/token/refresh`, {
    method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({refresh_token: refresh})
  });
  if(!res.ok){
    // refresh failed
    logout();
    return null;
  }
  const data = await res.json();
  localStorage.setItem('access_token', data.access_token);
  localStorage.setItem('refresh_token', data.refresh_token);
  return data.access_token;
}

export async function fetchWithAuth(url, opts={}){
  const API = url.startsWith('http') ? url : (API_BASE + url);
  const token = getAccessToken();
  opts.headers = opts.headers || {};
  if(token) opts.headers['Authorization'] = 'Bearer ' + token;
  let res = await fetch(API, opts);
  if(res.status === 401){
    const newToken = await refreshToken();
    if(!newToken) throw new Error('Unauthorized');
    opts.headers['Authorization'] = 'Bearer ' + newToken;
    res = await fetch(API, opts);
  }
  return res;
}
