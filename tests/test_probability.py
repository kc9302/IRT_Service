import pytest
import numpy as np
from typing import List

from irt_core import (
    ItemParameter,
    threepl_probability,
    threepl_probability_vectorized,
    compute_probability_for_items,
    compute_probability_matrix
)


class TestProbability:
    """정답 확률 계산 모듈 테스트"""
    
    @pytest.fixture
    def sample_item(self) -> ItemParameter:
        """샘플 문항"""
        return ItemParameter(item_id="item_001", a=1.5, b=0.0, c=0.2)
    
    @pytest.fixture
    def sample_items(self) -> List[ItemParameter]:
        """샘플 문항 리스트"""
        return [
            ItemParameter(item_id="item_001", a=1.5, b=-1.0, c=0.2),
            ItemParameter(item_id="item_002", a=1.0, b=0.0, c=0.25),
            ItemParameter(item_id="item_003", a=0.8, b=1.0, c=0.2),
        ]
    
    # ==================== 기본 확률 계산 테스트 ====================
    
    def test_probability_range(self, sample_item):
        """확률은 [0, 1] 범위 내여야 함"""
        for theta in np.linspace(-5, 5, 11):
            prob = threepl_probability(
                theta, sample_item.a, sample_item.b, sample_item.c
            )
            assert 0 <= prob <= 1, f"확률이 범위 벗어남: {prob}"
    
    def test_probability_at_difficulty_point(self, sample_item):
        """
        θ = b (난이도) 일 때,
        P(correct) = c + (1-c)/2 ≈ guessing + 0.5 * (1 - guessing)
        """
        # θ = b일 때
        prob_at_b = threepl_probability(
            sample_item.b, sample_item.a, sample_item.b, sample_item.c
        )
        expected = sample_item.c + (1 - sample_item.c) / 2
        
        assert abs(prob_at_b - expected) < 0.01, \
            f"θ=b일 때 확률이 예상값과 다름: {prob_at_b} vs {expected}"
    
    def test_probability_at_extreme_low_theta(self, sample_item):
        """
        θ → -∞ 일 때, P(correct) → c (추측도)
        """
        prob_low = threepl_probability(-10, sample_item.a, sample_item.b, sample_item.c)
        
        assert abs(prob_low - sample_item.c) < 0.01, \
            f"θ=-10일 때 확률이 c에 수렴해야 함: {prob_low} vs {sample_item.c}"
    
    def test_probability_at_extreme_high_theta(self, sample_item):
        """
        θ → +∞ 일 때, P(correct) → 1.0
        """
        prob_high = threepl_probability(10, sample_item.a, sample_item.b, sample_item.c)
        
        assert abs(prob_high - 1.0) < 0.01, \
            f"θ=10일 때 확률이 1에 수렴해야 함: {prob_high}"
    
    # ==================== Monotonicity 테스트 ====================
    
    def test_probability_monotonicity(self, sample_item):
        """
        θ가 증가할수록 정답 확률도 증가해야 함 (단조성)
        """
        thetas = np.linspace(-3, 3, 10)
        probabilities = [
            threepl_probability(t, sample_item.a, sample_item.b, sample_item.c)
            for t in thetas
        ]
        
        # 모든 연속된 쌍에 대해 확률이 증가해야 함
        for i in range(len(probabilities) - 1):
            assert probabilities[i] <= probabilities[i + 1], \
                f"단조성 위반: P({thetas[i]})={probabilities[i]} > P({thetas[i+1]})={probabilities[i+1]}"
    
    def test_discrimination_effect(self):
        """
        판별도(a)가 높을수록 ICC 곡선이 가팔라야 함
        """
        b, c = 0.0, 0.2
        theta = 0.5
        
        prob_low_a = threepl_probability(theta, a=0.5, b=b, c=c)
        prob_high_a = threepl_probability(theta, a=2.0, b=b, c=c)
        
        # θ = b보다 클 때, a가 높을수록 확률이 커야 함
        assert prob_high_a > prob_low_a, \
            f"판별도 증가 시 확률이 증가해야 함: {prob_low_a} vs {prob_high_a}"
    
    def test_difficulty_shift(self):
        """
        난이도(b)가 증가하면 곡선이 오른쪽으로 이동해야 함
        """
        a, c = 1.5, 0.2
        theta = 1.0
        
        prob_easy = threepl_probability(theta, a, b=-1.0, c=c)
        prob_hard = threepl_probability(theta, a, b=1.0, c=c)
        
        # 같은 θ에서 난이도가 높을수록 확률이 낮아야 함
        assert prob_easy > prob_hard, \
            f"난이도 증가 시 확률이 감소해야 함: {prob_easy} vs {prob_hard}"
    
    def test_guessing_floor(self):
        """
        추측도(c)가 높을수록 최소 확률이 높아야 함
        """
        a, b, theta = 1.5, 0.0, -5.0
        
        prob_low_c = threepl_probability(theta, a, b, c=0.1)
        prob_high_c = threepl_probability(theta, a, b, c=0.3)
        
        # θ가 매우 낮을 때, c가 높을수록 확률이 높아야 함
        assert prob_high_c > prob_low_c, \
            f"추측도 증가 시 확률이 증가해야 함: {prob_low_c} vs {prob_high_c}"
    
    # ==================== 벡터화 테스트 ====================
    
    def test_vectorized_vs_scalar(self, sample_items):
        """벡터화 계산과 스칼라 계산 결과 동일성"""
        theta = 0.5
        
        a = np.array([p.a for p in sample_items])
        b = np.array([p.b for p in sample_items])
        c = np.array([p.c for p in sample_items])
        
        # 벡터화 계산
        vec_probs = threepl_probability_vectorized(theta, a, b, c)
        
        # 스칼라 계산
        scalar_probs = np.array([
            threepl_probability(theta, sample_items[i].a, sample_items[i].b, sample_items[i].c)
            for i in range(len(sample_items))
        ])
        
        np.testing.assert_array_almost_equal(vec_probs, scalar_probs)
    
    # ==================== 다중 학생 행렬 테스트 ====================
    
    def test_probability_matrix(self, sample_items):
        """정답 확률 행렬 계산"""
        thetas = np.array([-1.0, 0.0, 1.0])
        
        matrix = compute_probability_matrix(thetas, sample_items)
        
        assert matrix.shape == (3, 3), f"행렬 크기 오류: {matrix.shape}"
        assert np.all((matrix >= 0) & (matrix <= 1)), "확률 범위 오류"
        
        # 각 행이 θ 증가에 따라 증가해야 함 (대부분)
        for col in range(matrix.shape[1]):
            assert matrix[0, col] <= matrix[1, col] <= matrix[2, col], \
                f"열 {col}에서 단조성 위반"
    
    # ==================== 문항별 확률 계산 테스트 ====================
    
    def test_compute_probability_for_items(self, sample_items):
        """특정 θ에서 모든 문항의 확률 계산"""
        theta = 0.0
        results = compute_probability_for_items(theta, sample_items)
        
        assert len(results) == len(sample_items)
        
        for i, result in enumerate(results):
            assert result.item_id == sample_items[i].item_id
            assert 0 <= result.probability <= 1
            assert result.student_id == ""  # 초기값은 비어있음
