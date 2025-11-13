import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, charts, ai as ai_router
from dotenv import load_dotenv
load_dotenv()
app = FastAPI(title='AI Chart Scanner Backend')
frontend = os.getenv('FRONTEND_ORIGIN') or 'http://localhost:3000'
app.add_middleware(CORSMiddleware, allow_origins=[frontend], allow_methods=['*'], allow_headers=['*'])
app.include_router(auth.router, prefix='/api/auth')
app.include_router(charts.router, prefix='/api/charts')
app.include_router(ai_router.router, prefix='/api/ai')
@app.get('/')
def root(): return {'ok': True}
