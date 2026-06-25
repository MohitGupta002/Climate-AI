"""
FastAPI application entry point.
Registers all routers, middleware, and lifespan events.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import get_settings
from db.database import init_db
from api import chat, weather, aqi, flood, auth

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup, clean up on shutdown."""
    print("[INFO] Climate Risk Assistant starting up...")
    await init_db()
    print("[INFO] Database initialized")
    yield
    print("[INFO] Climate Risk Assistant shutting down...")


app = FastAPI(
    title="AI Climate Risk Assistant",
    description=(
        "An AI-powered chatbot that explains local climate hazards, "
        "their causes, prevention strategies, and relevant government schemes. "
        "Aligned with UN SDG 13 and India's NAPCC missions."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Routers ---
app.include_router(auth.router, prefix="/api", tags=["Auth"])
app.include_router(chat.router, prefix="/api", tags=["Chat"])
app.include_router(weather.router, prefix="/api", tags=["Weather"])
app.include_router(aqi.router, prefix="/api", tags=["Air Quality"])
app.include_router(flood.router, prefix="/api", tags=["Flood"])


# --- Root & Health ---
@app.get("/", tags=["Health"])
async def root():
    return {
        "name": "AI Climate Risk Assistant",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health():
    return JSONResponse({"status": "ok", "environment": settings.app_env})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=settings.debug,
    )
