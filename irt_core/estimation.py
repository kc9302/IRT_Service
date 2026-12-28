import numpy as np
from typing import List, Tuple, Optional
from girth import ability_3pl_map
from .data_models import ItemParameter, StudentResponse, AbilityEstimationResult


def estimate_student_ability(
    item_params: List[ItemParameter],
    student_responses: List[int],
    initial_theta: float = 0.0
) -> Tuple[float, Optional[float]]:
    """
    학생 능력(θ)을 MAP(Maximum A Posteriori) 방식으로 추정
    
    Args:
        item_params: 문항 파라미터 리스트
        student_responses: 학생의 0/1 응답 리스트
        initial_theta: 초기 θ 값 (기본값: 0.0)
    
    Returns:
        (theta: 추정된 능력값, se: 표준오차)
    """
    
    # 입력 검증
    if len(item_params) != len(student_responses):
        raise ValueError(f"문항 수({len(item_params)})와 응답 수({len(student_responses)})가 불일치")
    
    if len(item_params) == 0:
        raise ValueError("최소 1개 이상의 문항이 필요합니다")
    
    # Numpy 배열로 변환
    responses = np.array(student_responses, dtype=int)
    difficulty = np.array([p.b for p in item_params])
    discrimination = np.array([p.a for p in item_params])
    guessing = np.array([p.c for p in item_params])
    
    # 3PL 파라미터 배열 구성 (나중에 표준오차 계산용)
    item_params_array = np.array([
        [p.a, p.b, p.c] for p in item_params
    ])
    
    try:
        # girth의 ability_3pl_map은 [n_items, n_participants] 2D 배열을 기대함
        # 단일 학생의 응답을 2D 배열로 변환: [n_items, 1]
        responses_2d = responses.reshape(-1, 1)
        
        # ability_3pl_map(dataset, difficulty, discrimination, guessing)
        theta_array = ability_3pl_map(responses_2d, difficulty, discrimination, guessing)
        
        # 결과는 배열이므로 첫 번째 요소 추출
        theta = float(theta_array[0]) if isinstance(theta_array, np.ndarray) else float(theta_array)
        
        # 표준오차 계산 (Fisher Information 기반)
        se = calculate_standard_error(theta, item_params_array, responses)
        
        return theta, se
    
    except Exception as e:
        raise RuntimeError(f"능력 추정 중 오류 발생: {str(e)}")

def estimate_multiple_students(
    item_params: List[ItemParameter],
    student_responses_list: List[StudentResponse]
) -> List[AbilityEstimationResult]:

    results = []
    
    for student_response in student_responses_list:
        # 예외는 감싸지 말고 그대로 전파해야 함 (ValueError 유지)
        theta, se = estimate_student_ability(
            item_params,
            student_response.responses
        )
        
        results.append(
            AbilityEstimationResult(
                student_id=student_response.student_id,
                theta=theta,
                se=se
            )
        )
    
    return results

# def estimate_multiple_students(
#     item_params: List[ItemParameter],
#     student_responses_list: List[StudentResponse]
# ) -> List[AbilityEstimationResult]:
#     """
#     여러 학생의 능력을 일괄 추정
    
#     Args:
#         item_params: 문항 파라미터 리스트 (모든 학생 동일)
#         student_responses_list: 학생별 응답 데이터 리스트
    
#     Returns:
#         능력 추정 결과 리스트
#     """
#     results = []
    
#     for student_response in student_responses_list:
#         try:
#             theta, se = estimate_student_ability(
#                 item_params,
#                 student_response.responses
#             )
            
#             result = AbilityEstimationResult(
#                 student_id=student_response.student_id,
#                 theta=theta,
#                 se=se
#             )
#             results.append(result)
        
#         except Exception as e:
#             raise RuntimeError(f"학생 {student_response.student_id} 추정 실패: {str(e)}")
    
    return results


def calculate_standard_error(
    theta: float,
    item_params: np.ndarray,
    responses: np.ndarray
) -> float:
    """
    Fisher Information을 기반으로 표준오차 계산
    
    Args:
        theta: 추정된 능력값
        item_params: 문항 파라미터 배열 (shape: n_items x 3)
        responses: 학생 응답 배열
    
    Returns:
        표준오차
    """
    a = item_params[:, 0]
    b = item_params[:, 1]
    c = item_params[:, 2]
    
    # 3PL 정답 확률
    exp_term = np.exp(-a * (theta - b))
    p = c + (1 - c) / (1 + exp_term)
    
    # Fisher Information (3PL): a^2 * ((P - c) / (1 - c))^2 * (1 - P) / P
    # c = 0이면 2PL의 a^2 * P * (1 - P)와 같다
    fisher_info = np.sum(
        (a ** 2) * ((p - c) / (1 - c)) ** 2 * (1 - p) / p
    )
    
    # 표준오차 (Fisher Information의 역수의 제곱근)
    if fisher_info > 0:
        se = 1.0 / np.sqrt(fisher_info)
    else:
        se = float('inf')
    
    return se
