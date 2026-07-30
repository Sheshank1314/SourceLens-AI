import logging
import sys
from rich.logging import RichHandler
from app.config import LOG_LEVEL

def get_logger(name: str) -> logging.Logger:
    """
    Creates and configures a professional logger using rich for terminal output.
    """
    logger = logging.getLogger(name)
    
    # Only configure if not already configured to avoid duplicate logs
    if not logger.handlers:
        logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))
        
        # Use RichHandler for beautiful, readable console logs
        handler = RichHandler(
            rich_tracebacks=True,
            markup=True,
            show_time=True,
            show_level=True,
            show_path=False
        )
        
        formatter = logging.Formatter("%(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        # Prevent propagation to root logger
        logger.propagate = False
        
    return logger
