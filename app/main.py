from fastapi import FastAPI
from app.router import api_router

app = FastAPI(title="Data Analyst Agent API", version="1.0.0")
app.include_router(api_router)

@app.get("/")
def root():
    return {"ok": True, "service": "Data Analyst Agent API"}
