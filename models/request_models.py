from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AnalyzeRequest(BaseModel):
    """Request model for sector analysis."""
    sector: str = Field(..., min_length=3, max_length=50, description="Sector name for analysis")
    depth: Optional[str] = Field("detailed", description="Analysis depth: 'brief' or 'detailed'")
    
    class Config:
        schema_extra = {
            "example": {
                "sector": "pharmaceuticals",
                "depth": "detailed"
            }
        }


class AnalyzeResponse(BaseModel):
    """Response model for analysis results."""
    status: str = Field("success", description="Status of the analysis")
    sector: str = Field(..., description="Analyzed sector")
    report_markdown: str = Field(..., description="Markdown formatted market analysis report")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    session_id: str = Field(..., description="Session identifier")
    
    class Config:
        schema_extra = {
            "example": {
                "status": "success",
                "sector": "pharmaceuticals",
                "report_markdown": "# Pharmaceuticals Sector Analysis\n\n## Market Overview\n...",
                "timestamp": "2024-01-15T10:30:00",
                "session_id": "session_123"
            }
        }


class TokenResponse(BaseModel):
    """Response model for token generation."""
    access_token: str
    token_type: str
    expires_in: int


class ErrorResponse(BaseModel):
    """Response model for errors."""
    error: str
    detail: str
    status_code: int


class HealthCheckResponse(BaseModel):
    """Response model for health check."""
    status: str
    version: str
    timestamp: datetime
