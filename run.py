"""
Run the FastAPI application.

Usage:
    python run.py
    
For production:
    python run.py --workers 4
"""

import uvicorn
import argparse
from app.main import app


def main():
    """Run the FastAPI application."""
    parser = argparse.ArgumentParser(description="Run Trade Opportunities API")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--workers", type=int, default=1, help="Number of workers")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    parser.add_argument("--log-level", default="info", help="Log level")
    
    args = parser.parse_args()
    
    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        workers=args.workers if args.workers > 1 else None,
        reload=args.reload,
        log_level=args.log_level
    )


if __name__ == "__main__":
    main()
