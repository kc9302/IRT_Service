"""데이터 모델 (한국어 주석)

ItemParameter, StudentResponse, AbilityEstimationResult, ProbabilityResult 등

프로젝트 전반에서 사용하는 Pydantic 모델 및 데이터 클래스를 정의합니다.

"""



from pydantic import BaseModel, Field, ConfigDict

from typing import List, Optional





class ItemParameter(BaseModel):

    """문항 파라미터 (3PL 모형)"""

    model_config = ConfigDict(json_schema_extra={

        "example": {

            "item_id": "item_001",

            "a": 1.5,

            "b": 0.0,

            "c": 0.2

        }

    })

    

    item_id: str

    a: float = Field(..., description="난이도 구분도 (discrimination)")

    b: float = Field(..., description="난이도 (difficulty)")

    c: float = Field(..., description="추측도 (guessing)")





class StudentResponse(BaseModel):

    """학생 응답 데이터"""

    model_config = ConfigDict(json_schema_extra={

        "example": {

            "student_id": "student_001",

            "responses": [1, 0, 1, 1, 0]

        }

    })

    

    student_id: str

    responses: List[int] = Field(..., description="0/1 응답 배열")





class AbilityEstimationResult(BaseModel):

    """능력 추정 결과"""

    model_config = ConfigDict(json_schema_extra={

        "example": {

            "student_id": "student_001",

            "theta": 0.45,

            "se": 0.32

        }

    })

    

    student_id: str

    theta: float = Field(..., description="추정된 능력값")

    se: Optional[float] = Field(None, description="표준오차")





class ProbabilityResult(BaseModel):

    """정답 확률 예측 결과"""

    model_config = ConfigDict(json_schema_extra={

        "example": {

            "student_id": "student_001",

            "item_id": "item_001",

            "probability": 0.78

        }

    })

    

    student_id: str

    item_id: str

    probability: float = Field(..., ge=0, le=1, description="정답 확률 (0~1)")

