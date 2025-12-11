import time
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetrics:
    """성능 메트릭 데이터 클래스"""
    endpoint: str
    method: str
    status_code: int
    response_time_ms: float
    timestamp: str
    request_size: int
    response_size: int
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """딕셔너리로 변환"""
        return asdict(self)
    
    def log_metric(self):
        """메트릭 로깅"""
        logger.info(
            f"📊 API 요청 | "
            f"Endpoint: {self.endpoint} | "
            f"Method: {self.method} | "
            f"Status: {self.status_code} | "
            f"응답시간: {self.response_time_ms:.2f}ms | "
            f"요청크기: {self.request_size}B | "
            f"응답크기: {self.response_size}B"
        )


class MetricsCollector:
    """메트릭 수집 클래스"""
    
    def __init__(self):
        self.metrics_list = []
    
    def record_metric(self, metric: PerformanceMetrics):
        """메트릭 기록"""
        self.metrics_list.append(metric)
        metric.log_metric()
    
    def get_average_response_time(self, endpoint: Optional[str] = None) -> float:
        """평균 응답시간"""
        metrics = self.metrics_list
        
        if endpoint:
            metrics = [m for m in metrics if m.endpoint == endpoint]
        
        if not metrics:
            return 0.0
        
        return sum(m.response_time_ms for m in metrics) / len(metrics)
    
    def get_error_count(self) -> int:
        """에러 개수"""
        return sum(1 for m in self.metrics_list if m.status_code >= 400)
    
    def get_success_rate(self) -> float:
        """성공률 (2xx, 3xx 상태 코드)"""
        if not self.metrics_list:
            return 0.0
        
        success = sum(1 for m in self.metrics_list if m.status_code < 400)
        return (success / len(self.metrics_list)) * 100
    
    def get_statistics(self) -> Dict[str, Any]:
        """통계 정보"""
        return {
            "total_requests": len(self.metrics_list),
            "error_count": self.get_error_count(),
            "success_rate": f"{self.get_success_rate():.2f}%",
            "avg_response_time_ms": f"{self.get_average_response_time():.2f}",
            "timestamp": datetime.now().isoformat()
        }


# 글로벌 메트릭 수집기
metrics_collector = MetricsCollector()