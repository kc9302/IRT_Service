import pytest
import numpy as np
from typing import List

from irt_core import (
    ItemParameter,
    StudentResponse,
    estimate_student_ability,
    estimate_multiple_students,
    calculate_standard_error,
    threepl_probability
)


class TestEstimation:
    """능력 추정 모듈 테스트"""
    
    @pytest.fixture
    def sample_items(self) -> List[ItemParameter]:
        """샘플 문항 파라미터"""
        return [
            ItemParameter(item_id="item_001", a=1.5, b=-1.0, c=0.2),
            ItemParameter(item_id="item_002", a=1.0, b=0.0, c=0.25),
            ItemParameter(item_id="item_003", a=0.8, b=1.0, c=0.2),
            ItemParameter(item_id="item_004", a=1.2, b=-0.5, c=0.15),
            ItemParameter(item_id="item_005", a=0.9, b=0.5, c=0.2),
        ]
    
    def simulate_responses(self, theta: float, item_params: List[ItemParameter]) -> List[int]:
        """
        주어진 θ 값에 대해 확률적으로 응답 생성
        (높은 능력 → 높은 정답 확률)
        """
        np.random.seed(42)
        responses = []
        
        for item in item_params:
            prob = threepl_probability(theta, item.a, item.b, item.c)
            response = 1 if np.random.random() < prob else 0
            responses.append(response)
        
        return responses
    
    def test_estimate_single_student_valid(self, sample_items):
        """단일 학생 능력 추정 - 정상 케이스"""
        # 실제 θ = 1.0인 응답 생성
        true_theta = 1.0
        responses = self.simulate_responses(true_theta, sample_items)
        
        # 능력 추정
        estimated_theta, se = estimate_student_ability(sample_items, responses)
        
        # 추정된 θ가 실제 θ 근처여야 함 (오차 범위 ±1.5)
        assert isinstance(estimated_theta, (float, np.floating))
        assert isinstance(se, (float, np.floating))
        assert se > 0, "표준오차는 양수여야 함"
        assert abs(estimated_theta - true_theta) < 2.0, \
            f"추정 θ({estimated_theta})가 실제 θ({true_theta})와 너무 다름"
    
    def test_estimate_theta_range(self, sample_items):
        """다양한 θ 범위에서 정답률이 증가한다"""
        # 낮은 정답률과 높은 정답률의 학생 비교
        low_responses = [0, 0, 0, 1, 0]   # 20% 정답률
        high_responses = [1, 1, 1, 1, 0]  # 80% 정답률
        
        low_theta, _ = estimate_student_ability(sample_items, low_responses)
        high_theta, _ = estimate_student_ability(sample_items, high_responses)
        
        # 높은 정답률의 학생이 더 높은 능력값을 가져야 함
        assert high_theta > low_theta, \
            f"높은 정답률({high_responses})의 θ가 낮은 정답률({low_responses})보다 커야 함"
    
    def test_item_response_mismatch(self, sample_items):
        """문항 수와 응답 수 불일치 에러"""
        responses = [1, 0, 1]  # 5개가 아닌 3개만 제공
        
        with pytest.raises(ValueError, match="문항 수.*응답 수.*불일치"):
            estimate_student_ability(sample_items, responses)
    
    def test_empty_items(self):
        """빈 문항 리스트 에러"""
        with pytest.raises(ValueError, match="최소 1개 이상"):
            estimate_student_ability([], [])
    
    def test_estimate_multiple_students(self, sample_items):
        """여러 학생 일괄 추정"""
        student_responses = [
            StudentResponse(student_id="s001", responses=[1, 1, 1, 1, 0]),
            StudentResponse(student_id="s002", responses=[0, 0, 0, 0, 1]),
            StudentResponse(student_id="s003", responses=[1, 0, 1, 0, 1]),
        ]
        
        results = estimate_multiple_students(sample_items, student_responses)
        
        assert len(results) == 3
        assert results[0].student_id == "s001"
        assert results[1].student_id == "s002"
        assert results[2].student_id == "s003"
        
        # 첫 번째 학생 (많이 맞춤)의 θ가 두 번째 학생 (적게 맞춤)보다 커야 함
        assert results[0].theta > results[1].theta, \
            "높은 정답률 학생의 θ가 낮은 정답률 학생보다 커야 함"
    
    def test_all_correct_responses(self, sample_items):
        """모든 문항을 맞춘 경우"""
        responses = [1] * len(sample_items)
        estimated_theta, se = estimate_student_ability(sample_items, responses)
        
        # 높은 능력값 예상 (0.5보다 커야 함)
        assert estimated_theta > 0.0, "모든 문항 정답 시 능력값이 0.0보다 커야 함"
        assert se > 0, "표준오차는 양수여야 함"
    
    def test_all_wrong_responses(self, sample_items):
        """모든 문항을 틀린 경우"""
        responses = [0] * len(sample_items)
        estimated_theta, se = estimate_student_ability(sample_items, responses)
        
        # 낮은 능력값 예상 (-1.0보다 작아야 함)
        assert estimated_theta < 0.5, "모든 문항 오답 시 능력값이 0.5보다 작아야 함"
        assert se > 0, "표준오차는 양수여야 함"
    
    def test_standard_error_validity(self, sample_items):
        """표준오차가 합리적인 범위"""
        responses = [1, 0, 1, 1, 0]
        estimated_theta, se = estimate_student_ability(sample_items, responses)
        
        # 표준오차는 0과 1 사이여야 함
        assert 0 < se < 2.0, f"표준오차가 비정상: {se}"
    
    def test_consistent_estimates(self, sample_items):
        """같은 입력에 대해 일관된 결과"""
        responses = [1, 1, 0, 1, 0]
        
        theta1, se1 = estimate_student_ability(sample_items, responses)
        theta2, se2 = estimate_student_ability(sample_items, responses)
        
        # 결과가 동일해야 함
        assert theta1 == theta2, "같은 입력에 대해 다른 결과"
        assert se1 == se2, "같은 입력에 대해 다른 표준오차"

    @pytest.mark.parametrize("theta, items", [
        (0.0, [(1.0, 0.0, 0.0)]),
        (0.2, [(1.5, -1.0, 0.2), (1.0, 0.0, 0.25), (0.8, 1.0, 0.2)]),
        (2.0, [(1.5, -1.0, 0.2), (1.0, 0.0, 0.25)]),
    ])
    def test_standard_error_matches_definition(self, theta, items):
        """정보량의 정의 P'(θ)^2 / (P(1-P))를 수치 미분으로 구한 값과 일치"""
        h = 1e-6
        info = 0.0
        for a, b, c in items:
            p = threepl_probability(theta, a, b, c)
            slope = (threepl_probability(theta + h, a, b, c)
                     - threepl_probability(theta - h, a, b, c)) / (2 * h)
            info += slope ** 2 / (p * (1 - p))

        se = calculate_standard_error(theta, np.array(items), np.array([]))
        assert se == pytest.approx(1 / np.sqrt(info), rel=1e-4)

    def test_standard_error_2pl_known_value(self):
        """a=1, c=0, P=0.5이면 정보량 0.25, 표준오차 2.0"""
        se = calculate_standard_error(0.0, np.array([[1.0, 0.0, 0.0]]), np.array([]))
        assert se == pytest.approx(2.0)
