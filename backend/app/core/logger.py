import logging
import os
from logging.handlers import RotatingFileHandler

# Ensure logs directory exists
LOGS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "logs")
os.makedirs(LOGS_DIR, exist_ok=True)

# Create a custom logger
logger = logging.getLogger("pharma_rag")
logger.setLevel(logging.INFO)

# Create handlers
log_file = os.path.join(LOGS_DIR, "app.log")
file_handler = RotatingFileHandler(log_file, maxBytes=5000000, backupCount=5)
console_handler = logging.StreamHandler()

# Create formatters and add it to handlers
log_format = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(log_format)
console_handler.setFormatter(log_format)

# Add handlers to the logger
if not logger.handlers:
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

def get_logger():
    return logger
