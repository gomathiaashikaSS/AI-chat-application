
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.chat import router

app = FastAPI(
    title="Chat Application",
    description="Streaming Chat API",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Register chat routes
app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "Chat API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


