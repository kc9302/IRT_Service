import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path

# 로그 디렉토리 생성
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

# 로그 파일명
LOG_FILE = LOG_DIR / f"irt_service_{datetime.now().strftime('%Y%m%d')}.log"
ERROR_LOG_FILE = LOG_DIR / f"irt_service_error_{datetime.now().strftime('%Y%m%d')}.log"

# 로그 포맷
LOG_FORMAT = logging.Formatter(
    fmt='[%(asctime)s] %(levelname)-8s - %(name)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

JSON_LOG_FORMAT = logging.Formatter(
    fmt='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "logger": "%(name)s", "message": "%(message)s"}',
    datefmt='%Y-%m-%d %H:%M:%S'
)


def setup_logging(name: str, level=logging.INFO) -> logging.Logger:
    """
    로거 설정
    
    Args:
        name: 로거 이름 (__name__ 사용)
        level: 로깅 레벨 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        설정된 로거
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # 이미 핸들러가 있으면 반환
    if logger.handlers:
        return logger
    
    # 📄 파일 핸들러 - 일반 로그 (회전식)
    file_handler = logging.handlers.RotatingFileHandler(
        filename=LOG_FILE,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,  # 최대 5개 파일 유지
        encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(LOG_FORMAT)
    logger.addHandler(file_handler)
    
    # 📄 파일 핸들러 - 에러 로그 (회전식)
    error_handler = logging.handlers.RotatingFileHandler(
        filename=ERROR_LOG_FILE,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(LOG_FORMAT)
    logger.addHandler(error_handler)
    
    # 🖥️ 콘솔 핸들러
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(LOG_FORMAT)
    logger.addHandler(console_handler)
    
    return logger