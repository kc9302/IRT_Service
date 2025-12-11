"""
애플리케이션 설정
"""

import os
from pathlib import Path

# 프로젝트 루트
PROJECT_ROOT = Path(__file__).parent

# 로깅 설정
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# FastAPI 설정
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
API_RELOAD = os.getenv("API_RELOAD", "true").lower() == "true"

# 메트릭 설정
METRICS_ENABLED = os.getenv("METRICS_ENABLED", "true").lower() == "true"