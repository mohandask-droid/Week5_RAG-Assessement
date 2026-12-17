from fastapi import FastAPI
from app.routes.api import router

app = FastAPI(title="Enterprise Search Assistant - Week 5")
app.include_router(router)
