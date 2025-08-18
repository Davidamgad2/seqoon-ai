from fastapi import FastAPI
from src.core.config import settings, custom_openapi

API_V1_PREFIX = "/api"


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
)


app.openapi = lambda: custom_openapi(app)
