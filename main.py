from irt_core.logging_config import setup_logging
from config import API_HOST, API_PORT, API_RELOAD
import logging
import uvicorn

logger = setup_logging(__name__)


def run_model() -> str:
    """
    배치 처리용 함수 (현재는 빈 실행)
    """
    logger.info("📊 배치 처리 시작")
    result_code = "SUCCESS"

    try:
        # 현재 Spark/Cassandra 처리 없음
        logger.info("✅ 배치 처리 완료")
    except Exception as e:
        logger.error(f"❌ 배치 처리 오류: {str(e)}", exc_info=True)
        result_code = "FAILED"

    return result_code


if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("🚀 IRT 3PL 서비스 시작")
    logger.info(f"🌐 API 엔드포인트: http://{API_HOST}:{API_PORT}")
    logger.info(f"📖 API 문서: http://{API_HOST}:{API_PORT}/docs")
    logger.info("=" * 60)

    # 필요 시 활성화
    # response_dict = run_model()

    # FastAPI 실행
    try:
        logger.info(f"🚀 서버 시작: {API_HOST}:{API_PORT}")
        
        uvicorn.run(
            "api.rest:app",
            host=API_HOST,
            port=API_PORT,
            reload=API_RELOAD,
            log_config={
                "version": 1,
                "disable_existing_loggers": False,
                "formatters": {
                    "default": {
                        "format": "[%(asctime)s] %(levelname)-8s - %(message)s",
                    },
                },
            }
        )
    except Exception as e:
        logger.error(f"❌ 서버 시작 오류: {str(e)}", exc_info=True)
        raise
