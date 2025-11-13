from fastapi import APIRouter, UploadFile, File, HTTPException, Header
import os, aiofiles
from ..db import get_db
import httpx
router = APIRouter()
UPLOAD_DIR = os.getenv('UPLOAD_DIR','/app/uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)
AI_URL = os.getenv('AI_SERVICE_URL','http://ai_service:8000/predict')
@router.post('/upload')
async def upload_chart(file: UploadFile = File(...), authorization: str = Header(None)):
    content = await file.read()
    filename = f"{file.filename}"
    path = os.path.join(UPLOAD_DIR, filename)
    async with aiofiles.open(path, 'wb') as f:
        await f.write(content)
    try:
        async with httpx.AsyncClient() as client:
            files = {'file': (filename, content, file.content_type)}
            resp = await client.post(AI_URL, files=files, timeout=60)
            resp.raise_for_status()
            data = resp.json()
    except Exception as e:
        data = {'error': str(e)}
    db = get_db()
    charts = db.charts
    doc = {'fileName': filename, 'filePath': path, 'patterns': data.get('patterns', data.get('pattern', []))}
    await charts.insert_one(doc)
    return {'file': filename, 'ai': data}
@router.get('/list')
async def list_charts():
    db = get_db()
    items = []
    async for d in db.charts.find().sort(' _id', -1).limit(50):
        items.append({'id': str(d.get('_id')), 'fileName': d.get('fileName')})
    return items
