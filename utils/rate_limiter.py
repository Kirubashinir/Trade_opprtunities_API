"""Rate limiting implementation for API endpoints."""

from datetime import datetime, timedelta
from typing import Dict, List
from collections import defaultdict
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class RequestWindow:
    """Tracks requests within a time window."""
    
    def __init__(self, window_start: datetime, window_duration: int):
        self.window_start = window_start
        self.window_duration = window_duration  # in seconds
        self.requests: List[datetime] = []
    
    def is_expired(self) -> bool:
        """Check if the window has expired."""
        window_end = self.window_start + timedelta(seconds=self.window_duration)
        return datetime.utcnow() > window_end
    
    def add_request(self):
        """Record a request."""
        self.requests.append(datetime.utcnow())
    
    def get_count(self) -> int:
        """Get number of requests in this window."""
        return len(self.requests)


class RateLimiter:
    """Rate limiter for tracking API usage per user/session."""
    
    def __init__(self, requests_limit: int = None, window_seconds: int = None):
        self.requests_limit = requests_limit or settings.RATE_LIMIT_REQUESTS
        self.window_seconds = window_seconds or settings.RATE_LIMIT_WINDOW_SECONDS
        self._windows: Dict[str, List[RequestWindow]] = defaultdict(list)
    
    def is_allowed(self, identifier: str) -> bool:
        """
        Check if a request is allowed for the given identifier (user_id/session_id).
        Returns True if within limit, False if rate limited.
        """
        now = datetime.utcnow()
        windows = self._windows[identifier]
        
        # Remove expired windows
        windows[:] = [w for w in windows if not w.is_expired()]
        
        # Check current window
        if windows and not windows[-1].is_expired():
            current_window = windows[-1]
            if current_window.get_count() >= self.requests_limit:
                logger.warning(f"Rate limit exceeded for {identifier}")
                return False
            current_window.add_request()
        else:
            # Create new window
            new_window = RequestWindow(now, self.window_seconds)
            new_window.add_request()
            windows.append(new_window)
        
        return True
    
    def get_remaining_requests(self, identifier: str) -> int:
        """Get remaining requests for the current window."""
        windows = self._windows[identifier]
        
        # Remove expired windows
        windows[:] = [w for w in windows if not w.is_expired()]
        
        if windows and not windows[-1].is_expired():
            current_window = windows[-1]
            return max(0, self.requests_limit - current_window.get_count())
        
        return self.requests_limit
    
    def get_reset_time(self, identifier: str) -> datetime:
        """Get when the rate limit resets."""
        windows = self._windows[identifier]
        
        if windows and not windows[-1].is_expired():
            current_window = windows[-1]
            return current_window.window_start + timedelta(seconds=current_window.window_duration)
        
        return datetime.utcnow()
    
    def reset_user(self, identifier: str):
        """Reset rate limit for a user."""
        if identifier in self._windows:
            del self._windows[identifier]
        logger.info(f"Reset rate limit for {identifier}")
    
    def cleanup_expired(self):
        """Clean up expired windows."""
        for identifier in list(self._windows.keys()):
            windows = self._windows[identifier]
            windows[:] = [w for w in windows if not w.is_expired()]
            if not windows:
                del self._windows[identifier]


# Global rate limiter instance
rate_limiter = RateLimiter()
