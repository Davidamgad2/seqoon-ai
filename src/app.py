from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.core.config import settings, custom_openapi
from src.api.v1.endpoints.chat import chat_router
from src.api.v1.endpoints.users import auth_router


API_V1_PREFIX = "/api/v1"


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(chat_router, prefix=API_V1_PREFIX)
app.include_router(auth_router, prefix=API_V1_PREFIX)
app.openapi = lambda: custom_openapi(app)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "seqoon-chat"}
