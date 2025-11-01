"""
Configuration and utility functions.
"""
import os
from pathlib import Path


class Config:
    """Application configuration."""
    
    # Default paths
    DEFAULT_CREDENTIALS_FILE = "credentials.json"
    
    # Mail database paths for different macOS versions
    MAIL_DB_PATHS = [
        "~/Library/Mail/V10/MailData/Envelope Index",
        "~/Library/Mail/V9/MailData/Envelope Index",
        "~/Library/Mail/V8/MailData/Envelope Index",
    ]
    
    # Outlook domains to filter
    OUTLOOK_DOMAINS = [
        "outlook.com",
        "hotmail.com",
        "live.com",
        "office365.com",
        "outlook.office365.com"
    ]
    
    @staticmethod
    def expand_path(path: str) -> str:
        """Expand user path and environment variables."""
        return os.path.expanduser(os.path.expandvars(path))
    
    @staticmethod
    def validate_file_exists(filepath: str, description: str = "File") -> bool:
        """
        Validate that a file exists.
        
        Args:
            filepath: Path to file.
            description: Description for error message.
        
        Returns:
            True if file exists, False otherwise.
        """
        expanded_path = Config.expand_path(filepath)
        if not os.path.exists(expanded_path):
            print(f"❌ {description} not found: {expanded_path}")
            return False
        return True
