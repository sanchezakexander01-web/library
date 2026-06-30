from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.config import settings
from backend.api.routes import auth
from backend.api.routes import modules

app = FastAPI(
    title=settings.APP_NAME,
    description='API Backend para ColorKids',
    version='1.0.0'
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(auth.router)
app.include_router(modules.router)


@app.get('/')
def root():
    return {'message': f'Bienvenido a {settings.APP_NAME} API'}


@app.get('/health')
def health():
    return {'status': 'ok', 'app': settings.APP_NAME}