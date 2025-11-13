from fastapi import APIRouter, UploadFile, File, HTTPException
import os, httpx
router = APIRouter()
AI_URL = os.getenv('AI_SERVICE_URL','http://ai_service:8000/predict')
@router.post('/predict')
async def proxy_predict(file: UploadFile = File(...)):
    try:
        content = await file.read()
        async with httpx.AsyncClient() as client:
            files = {'file': (file.filename, content, file.content_type)}
            resp = await client.post(AI_URL, files=files, timeout=60)
            resp.raise_for_status()
            return resp.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
