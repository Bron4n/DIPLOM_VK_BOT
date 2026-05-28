import logging
import os
from datetime import datetime

os.makedirs("logs", exist_ok=True)

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def log_error(error_type: str, message: str, exception: Exception = None):
    """Логирует ошибку"""
    if exception:
        logger.error(f"[{error_type}] {message}: {str(exception)}")
    else:
        logger.error(f"[{error_type}] {message}")


def log_info(message: str):
    """Логирует информацию"""
    logger.info(message)


def log_warning(message: str):
    """Логирует предупреждение"""
    logger.warning(message)
