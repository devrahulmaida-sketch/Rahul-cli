"""
utils/logger.py — Logging
"""

import logging
from pathlib import Path
from datetime import datetime

class Logger:
    def __init__(self, log_dir: Path):
        self.log_file = log_dir / "rahul.log"
        logging.basicConfig(
            filename=str(self.log_file),
            level=logging.INFO,
            format='%(asctime)s [%(levelname)s] %(message)s'
        )
        self.logger = logging.getLogger("RahulCLI")
      
    def info(self, msg: str):
        self.logger.info(msg)
      
    def error(self, msg: str):
        self.logger.error(msg)
      
    def warning(self, msg: str):
        self.logger.warning(msg)