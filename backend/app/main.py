from fastapi import FastAPI

from app.config import add_cors_middleware
from app.routers.files import router

app = FastAPI(title="CleanSheet API")
add_cors_middleware(app)
app.include_router(router)
