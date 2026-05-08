import os
import time
import logging
from datetime import datetime, timedelta

logger = logging.getLogger("cleanup_service")

class CleanupService:
    @staticmethod
    def cleanup_uploads(storage_dir: str, retention_hours: int = 24):
        """Delete files older than retention_hours."""
        now = time.time()
        retention_seconds = retention_hours * 3600
        
        if not os.path.exists(storage_dir):
            return

        for f in os.listdir(storage_dir):
            file_path = os.path.join(storage_dir, f)
            if os.path.isfile(file_path):
                if os.stat(file_path).st_mtime < now - retention_seconds:
                    try:
                        os.remove(file_path)
                        logger.info(f"Deleted expired file: {f}")
                    except Exception as e:
                        logger.error(f"Failed to delete {f}: {str(e)}")
