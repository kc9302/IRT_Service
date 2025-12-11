from typing import Sequence, List, Union
import numpy as np
from .data_models import ItemParameter, ProbabilityResult


def threepl_probability(theta: float, a: float, b: float, c: float) -> float:
    """
    3PL 모형 정답 확률 계산 (단일 문항)
    
    공식: P(correct) = c + (1 - c) / (1 + exp(-a(θ - b)))
    
    Args:
        theta: 학생 능력값
        a: 난이도 구분도 (discrimination)
        b: 난이도 (difficulty)
        c: 추측도 (guessing)
    
    Returns:
        정답 확률 (0~1)
    """
    exp_term = np.exp(-a * (theta - b))
    probability = c + (1 - c) / (1 + exp_term)
    
    return float(np.clip(probability, 0.0, 1.0))


def threepl_probability_vectorized(
    theta: Union[float, np.ndarray],
    a: np.ndarray,
    b: np.ndarray,
    c: np.ndarray
) -> np.ndarray:
    """
    3PL 모형 정답 확률 계산 (벡터화)
    
    Args:
        theta: 학생 능력값 (스칼라 또는 배열)
        a: 난이도 구분도 배열
        b: 난이도 배열
        c: 추측도 배열
    
    Returns:
        정답 확률 배열
    """
    exp_term = np.exp(-a * (theta - b))
    probability = c + (1 - c) / (1 + exp_term)
    
    return np.clip(probability, 0.0, 1.0)


def compute_probability_for_items(
    theta: float,
    item_params: List[ItemParameter]
) -> List[ProbabilityResult]:
    """
    특정 θ 값에 대해 모든 문항의 정답 확률 계산
    
    Args:
        theta: 학생 능력값
        item_params: 문항 파라미터 리스트
    
    Returns:
        정답 확률 결과 리스트
    """
    results = []
    
    for item in item_params:
        prob = threepl_probability(theta, item.a, item.b, item.c)
        
        result = ProbabilityResult(
            student_id="",  # 나중에 채움
            item_id=item.item_id,
            probability=prob
        )
        results.append(result)
    
    return results


def compute_probability_matrix(
    thetas: np.ndarray,
    item_params: List[ItemParameter]
) -> np.ndarray:
    """
    다수의 θ 값에 대해 정답 확률 행렬 계산
    
    Args:
        thetas: 능력값 배열 (shape: n_students)
        item_params: 문항 파라미터 리스트
    
    Returns:
        정답 확률 행렬 (shape: n_students x n_items)
    """
    a = np.array([p.a for p in item_params])
    b = np.array([p.b for p in item_params])
    c = np.array([p.c for p in item_params])
    
    # Broadcasting을 통한 벡터 계산
    thetas_reshaped = thetas.reshape(-1, 1)  # (n_students, 1)
    
    probability_matrix = threepl_probability_vectorized(
        thetas_reshaped, a, b, c
    )
    
    return probability_matrix


def compute_probabilities_for_student(student_id: str,
                                      theta: float,
                                      item_ids: Sequence[str],
                                      a: Sequence[float],
                                      b: Sequence[float],
                                      c: Sequence[float]) -> Sequence[ProbabilityResult]:
    probs = threepl_probability(theta, a, b, c)
    return [ProbabilityResult(student_id=student_id, item_id=str(item_ids[i]), probability=float(probs[i]))
            for i in range(len(item_ids))]
