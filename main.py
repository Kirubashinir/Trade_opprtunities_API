"""FastAPI application initialization and configuration."""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from app.config import settings
from app.routes.analyze import router as analyze_router
from app.utils.session_store import session_store
from app.utils.rate_limiter import rate_limiter

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for application startup and shutdown.
    """
    logger.info("Application starting up...")
    yield
    logger.info("Application shutting down...")
    # Cleanup expired sessions and rate limit data
    session_store.cleanup_expired_sessions()
    rate_limiter.cleanup_expired()


def create_app() -> FastAPI:
    """
    Create and configure FastAPI application.
    
    Returns:
        Configured FastAPI application instance
    """
    app = FastAPI(
        title=settings.API_TITLE,
        description=settings.API_DESCRIPTION,
        version=settings.API_VERSION,
        lifespan=lifespan
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Adjust in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routers
    app.include_router(analyze_router)
    
    # Root endpoint
    @app.get("/")
    async def root():
        """Root endpoint with API information."""
        return {
            "message": "Trade Opportunities API",
            "version": settings.API_VERSION,
            "docs": "/docs",
            "endpoints": {
                "analyze": "/api/analyze/{sector}",
                "token": "/api/token",
                "health": "/api/health",
                "sectors": "/api/supported-sectors"
            }
        }
    
    logger.info(f"FastAPI application created: {settings.API_TITLE} v{settings.API_VERSION}")
    
    return app


# Create application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
