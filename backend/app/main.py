from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.database import connect_to_mongo, close_mongo_connection
from app.core.graph_db import neo4j_db
from app.api.endpoints import router as api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    await connect_to_mongo()
    await neo4j_db.connect()
    yield
    # Shutdown actions
    await close_mongo_connection()
    await neo4j_db.close()

app = FastAPI(
    title="Adaptive Career Twin AI",
    description="API for the AI-powered career twin and skill graph engine",
    version="1.0.0",
    lifespan=lifespan
)

# CORS config
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For dev, frontend will be at localhost:3000
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "Welcome to Adaptive Career Twin AI API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
