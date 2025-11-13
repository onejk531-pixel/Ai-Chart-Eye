import { useState } from 'react';
import { fetchWithAuth, logout } from '../utils/auth';
export default function Dashboard(){
  const [file,setFile]=useState(null); const [resData,setRes]=useState(null);
  const upload = async ()=>{
    if(!file) return alert('Select file');
    const fd = new FormData(); fd.append('file', file);
    try{
      const res = await fetchWithAuth('/api/charts/upload', { method: 'POST', body: fd });
      if(!res.ok){ if(res.status===401){ alert('Unauthorized'); logout(); window.location='/login'; } else { const err=await res.json(); alert('Error: '+err.detail); } return; }
      const data = await res.json(); setRes(data);
    }catch(e){ console.error(e); alert('Upload failed'); }
  }
  return (<div style={{padding:20}}><h1>Dashboard</h1><input type='file' onChange={e=>setFile(e.target.files[0])} /><button onClick={upload}>Upload</button><button onClick={()=>{logout(); window.location='/login'}}>Logout</button><pre>{resData?JSON.stringify(resData, null,2):''}</pre>{resData && resData.ai && resData.ai.heatmap_base64 && <div><h3>Heatmap</h3><img src={'data:image/png;base64,'+resData.ai.heatmap_base64} alt='heatmap' /></div>}</div>)
}
