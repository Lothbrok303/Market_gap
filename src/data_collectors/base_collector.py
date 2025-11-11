"""Base collector class with common error handling and retry logic."""
import logging
import time
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from functools import wraps

logger = logging.getLogger(__name__)


def retry_on_failure(max_retries: int = 3, delay: int = 1):
    """Decorator for retrying failed operations.
    
    Args:
        max_retries: Maximum number of retry attempts
        delay: Delay in seconds between retries
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        logger.warning(
                            f"{func.__name__} failed (attempt {attempt + 1}/{max_retries}): {str(e)}"
                        )
                        time.sleep(delay * (attempt + 1))  # Exponential backoff
                    else:
                        logger.error(f"{func.__name__} failed after {max_retries} attempts: {str(e)}")
            raise last_exception
        return wrapper
    return decorator


class BaseCollector(ABC):
    """Abstract base class for all data collectors."""
    
    def __init__(self, region: str):
        """Initialize collector.
        
        Args:
            region: Region identifier (singapore or general)
        """
        self.region = region
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    @abstractmethod
    def collect(self) -> List[Dict[str, Any]]:
        """Collect data from the source.
        
        Returns:
            List of data items, each with keys: title, description, url, source, metadata
        """
        pass
    
    def _normalize_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize collected item to standard format.
        
        Args:
            item: Raw item from source
            
        Returns:
            Normalized item with standard keys
        """
        return {
            "title": item.get("title", ""),
            "description": item.get("description", ""),
            "url": item.get("url", ""),
            "source": item.get("source", self.__class__.__name__),
            "metadata": item.get("metadata", {}),
            "region": self.region,
        }
    
    def _handle_error(self, error: Exception, context: str = ""):
        """Handle errors with logging.
        
        Args:
            error: Exception that occurred
            context: Additional context about the error
        """
        self.logger.error(f"Error in {self.__class__.__name__}: {context} - {str(error)}")
    
    def _rate_limit_delay(self, delay: float = 1.0):
        """Add delay to respect rate limits.
        
        Args:
            delay: Delay in seconds
        """
        time.sleep(delay)

