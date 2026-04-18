"""API routes for market analysis endpoints."""

import logging
from fastapi import APIRouter, Depends, Header, HTTPException, status
from fastapi.responses import JSONResponse
from app.models.request_models import AnalyzeRequest, AnalyzeResponse, TokenResponse, ErrorResponse
from app.services.data_collector import data_collector
from app.services.ai_analyzer import ai_analyzer
from app.utils.auth import auth_manager
from app.utils.rate_limiter import rate_limiter
from app.utils.session_store import session_store
from app.config import settings
from datetime import datetime, timedelta
from typing import Optional

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["analysis"])


def verify_auth(authorization: Optional[str] = Header(None)) -> str:
    """
    Verify JWT token from Authorization header.
    
    Args:
        authorization: Authorization header value
        
    Returns:
        User ID if valid
        
    Raises:
        HTTPException: If token is invalid or missing
    """
    if not authorization:
        # Create guest session
        guest_token = auth_manager.create_guest_token()
        user_id = auth_manager.verify_token(guest_token)
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        return user_id
    
    # Extract token from "Bearer <token>"
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication scheme"
            )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format"
        )
    
    # Verify token
    user_id = auth_manager.verify_token(token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    return user_id


@router.post("/token", response_model=TokenResponse)
async def get_token(user_id: Optional[str] = None) -> TokenResponse:
    """
    Generate an access token.
    
    Args:
        user_id: Optional user identifier. If not provided, generates guest token.
        
    Returns:
        TokenResponse with access token
    """
    try:
        if not user_id:
            user_id = f"guest_{datetime.utcnow().timestamp()}"
        
        access_token = auth_manager.create_access_token(user_id)
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )
    except Exception as e:
        logger.error(f"Error generating token: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate token"
        )


@router.get("/analyze/{sector}", response_model=AnalyzeResponse)
async def analyze_sector(
    sector: str,
    depth: Optional[str] = "detailed",
    authorization: Optional[str] = Header(None)
) -> AnalyzeResponse:
    """
    Analyze market opportunities for a specific sector.
    
    Args:
        sector: Sector name (e.g., 'pharmaceuticals', 'technology')
        depth: Analysis depth ('brief' or 'detailed')
        authorization: JWT token in "Bearer <token>" format
        
    Returns:
        AnalyzeResponse with markdown market analysis report
        
    Raises:
        HTTPException: If sector is invalid or rate limited
    """
    try:
        # Validate sector
        sector_lower = sector.lower().replace(" ", "_")
        if sector_lower not in settings.SUPPORTED_SECTORS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported sector. Supported sectors: {', '.join(settings.SUPPORTED_SECTORS)}"
            )
        
        # Verify authentication
        user_id = verify_auth(authorization)
        
        # Get or create user session
        session = session_store.get_user_session(user_id)
        if not session:
            session_id = session_store.create_session(user_id)
            session = session_store.get_session(session_id)
        else:
            session_id = session.session_id
        
        session.update_activity()
        
        # Check rate limiting
        if not rate_limiter.is_allowed(session_id):
            remaining_time = (
                rate_limiter.get_reset_time(session_id) - datetime.utcnow()
            ).total_seconds()
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded. Try again in {int(remaining_time)} seconds."
            )
        
        # Validate depth parameter
        if depth not in ["brief", "detailed"]:
            depth = "detailed"
        
        logger.info(f"Analyzing {sector_lower} sector for session {session_id}")
        
        # Log the request
        session.log_request("/analyze", sector_lower)
        
        # Collect market data
        logger.info(f"Collecting market data for {sector_lower}...")
        market_data = await data_collector.collect_market_data(sector_lower)
        
        # Analyze with AI
        logger.info(f"Analyzing market data with Gemini AI...")
        report_markdown = await ai_analyzer.analyze_market_data(
            sector_lower,
            market_data,
            depth
        )
        
        # Return response
        response = AnalyzeResponse(
            status="success",
            sector=sector_lower,
            report_markdown=report_markdown,
            session_id=session_id
        )
        
        logger.info(f"Successfully analyzed {sector_lower} for session {session_id}")
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during sector analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing sector analysis"
        )


@router.get("/supported-sectors")
async def get_supported_sectors():
    """
    Get list of supported sectors.
    
    Returns:
        List of supported sector names
    """
    return {
        "supported_sectors": settings.SUPPORTED_SECTORS,
        "count": len(settings.SUPPORTED_SECTORS)
    }


@router.get("/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        Health status
    """
    return {
        "status": "healthy",
        "version": settings.API_VERSION,
        "timestamp": datetime.utcnow()
    }
