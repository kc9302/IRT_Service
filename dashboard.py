import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import requests
import json
from typing import List, Dict, Any
import sys
import os

# 프로젝트 루트 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from irt_core import ItemParameter, StudentResponse, estimate_multiple_students, threepl_probability
from irt_core.metrics import metrics_collector

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 🎨 페이지 설정
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.set_page_config(
    page_title="IRT 3PL 대시보드",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS 스타일
st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .header-title {
        color: #1f77b4;
        font-size: 32px;
        font-weight: bold;
        margin-bottom: 20px;
    }
    </style>
""", unsafe_allow_html=True)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 📋 세션 상태 초기화
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

if 'results' not in st.session_state:
    st.session_state.results = None

if 'item_params' not in st.session_state:
    st.session_state.item_params = None

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 📊 유틸리티 함수
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def draw_icc_curve(a: float, b: float, c: float, title: str = "문항 특성곡선 (ICC)"):
    """IRT 문항 특성곡선 그리기"""
    theta_range = np.linspace(-4, 4, 100)
    probabilities = [threepl_probability(theta, a, b, c) for theta in theta_range]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=theta_range,
        y=probabilities,
        mode='lines',
        name='확률',
        line=dict(color='#1f77b4', width=3)
    ))
    
    # 난이도 지점 표시
    prob_at_b = threepl_probability(b, a, b, c)
    fig.add_trace(go.Scatter(
        x=[b],
        y=[prob_at_b],
        mode='markers+text',
        name='난이도(b)',
        marker=dict(size=10, color='red'),
        text=[f'b={b:.2f}'],
        textposition='top center'
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title="능력값 (θ)",
        yaxis_title="정답 확률 P(θ)",
        hovermode='x unified',
        height=400,
        showlegend=True,
        template='plotly_white'
    )
    
    return fig


def draw_student_distribution(results: List[Dict[str, Any]]):
    """학생 능력값 분포도"""
    df = pd.DataFrame(results)
    
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=df['theta'],
        name='능력값',
        nbinsx=20,
        marker=dict(color='#1f77b4'),
        opacity=0.7
    ))
    
    # 평균선
    mean_theta = df['theta'].mean()
    fig.add_vline(
        x=mean_theta,
        line_dash="dash",
        line_color="red",
        annotation_text=f"평균: {mean_theta:.2f}",
        annotation_position="top right"
    )
    
    fig.update_layout(
        title="학생 능력값 분포",
        xaxis_title="능력값 (θ)",
        yaxis_title="학생 수",
        height=400,
        template='plotly_white',
        showlegend=False
    )
    
    return fig


def draw_scatter_plot(results: List[Dict[str, Any]]):
    """학생별 능력값과 표준오차"""
    df = pd.DataFrame(results)
    df['student_id'] = df['student_id'].astype(str)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['student_id'],
        y=df['theta'],
        mode='markers',
        name='능력값',
        marker=dict(
            size=10,
            color=df['theta'],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="능력값")
        ),
        error_y=dict(
            type='data',
            array=df['se'],
            visible=True
        )
    ))
    
    fig.update_layout(
        title="학생별 능력값 (오차바: 표준오차)",
        xaxis_title="학생 ID",
        yaxis_title="능력값 (θ)",
        height=400,
        hovermode='x unified',
        template='plotly_white'
    )
    
    return fig


def draw_api_metrics():
    """API 성능 메트릭"""
    stats = metrics_collector.get_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "📊 총 요청 수",
            stats.get('total_requests', 0)
        )
    
    with col2:
        st.metric(
            "✅ 성공률",
            stats.get('success_rate', 'N/A')
        )
    
    with col3:
        st.metric(
            "⚠️ 에러 수",
            stats.get('error_count', 0)
        )
    
    with col4:
        avg_time = stats.get('avg_response_time_ms', '0')
        st.metric(
            "⏱️ 평균 응답시간",
            f"{avg_time}ms"
        )


def read_logs(num_lines: int = 50) -> str:
    """로그 파일 읽기"""
    log_dir = Path("logs")
    if not log_dir.exists():
        return "로그 파일이 없습니다."
    
    log_files = sorted(log_dir.glob("irt_service_*.log"), reverse=True)
    
    if not log_files:
        return "로그 파일이 없습니다."
    
    with open(log_files[0], 'r', encoding='utf-8') as f:
        lines = f.readlines()
        return ''.join(lines[-num_lines:])


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 🎯 메인 UI
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.markdown('<h1 class="header-title">📊 IRT 3PL 대시보드</h1>', unsafe_allow_html=True)

# 네비게이션
page = st.sidebar.radio(
    "📑 메뉴",
    [
        "🏠 홈",
        "📈 능력 추정",
        "📉 문항 분석",
        "📊 성능 메트릭",
        "📋 로그 뷰어"
    ]
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 🏠 홈
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

if page == "🏠 홈":
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("""
        ### 📊 IRT 3PL 서비스
        
        문항반응이론(IRT) 3모수 로지스틱 모형을 기반으로 한 학생 능력 추정 및 분석 도구입니다.
        
        **주요 기능:**
        - 🎓 학생 능력값 추정 (MAP 방식)
        - 📈 문항 특성곡선 시각화
        - 📊 성능 메트릭 모니터링
        - 📋 로그 분석
        """)
    
    with col2:
        st.success("""
        ### ✅ API 상태
        """)
        
        try:
            response = requests.get("http://localhost:8000/health", timeout=2)
            if response.status_code == 200:
                st.success("🟢 서버 정상 실행 중")
                data = response.json()
                st.json(data)
            else:
                st.error("🔴 서버 오류")
        except:
            st.error("🔴 서버에 연결할 수 없습니다")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 📈 능력 추정
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

elif page == "📈 능력 추정":
    st.header("📈 학생 능력 추정")
    
    # 문항 입력
    st.subheader("📋 문항 파라미터 입력")
    
    num_items = st.number_input(
        "문항 개수",
        min_value=1,
        max_value=50,
        value=3
    )
    
    items = []
    cols = st.columns(4)
    
    for i in range(num_items):
        with st.expander(f"문항 {i+1}"):
            item_id = st.text_input(f"문항 ID", value=f"item_{i+1:03d}", key=f"item_id_{i}")
            a = st.slider(f"a (난이도 구분도)", 0.1, 3.0, 1.0, key=f"a_{i}")
            b = st.slider(f"b (난이도)", -3.0, 3.0, 0.0, key=f"b_{i}")
            c = st.slider(f"c (추측도)", 0.0, 0.5, 0.2, key=f"c_{i}")
            
            items.append(ItemParameter(item_id=item_id, a=a, b=b, c=c))
    
    st.session_state.item_params = items
    
    # 학생 응답 입력
    st.subheader("👥 학생 응답 입력")
    
    st.info(f"📌 **문항 개수: {num_items}개** - 각 학생의 응답도 {num_items}개여야 합니다")
    
    num_students = st.number_input(
        "학생 수",
        min_value=1,
        max_value=100,
        value=3
    )
    
    students = []
    input_error = False
    
    for s in range(num_students):
        col1, col2 = st.columns([1, 4])
        
        with col1:
            student_id = st.text_input(f"학생 ID", value=f"s{s+1:03d}", key=f"student_{s}")
        
        with col2:
            responses = st.text_input(
                f"응답 (0: 오답, 1: 정답, 공백으로 구분)",
                value=" ".join(["1"] * num_items),
                key=f"responses_{s}",
                placeholder=f"예: {' '.join(['1']*num_items)}"
            )
        
        try:
            response_list = [int(r.strip()) for r in responses.split() if r.strip()]
            
            # ✅ 응답 개수 확인
            if len(response_list) != num_items:
                st.error(
                    f"❌ 학생 '{student_id}': 응답 개수가 맞지 않습니다. "
                    f"입력: {len(response_list)}개, 필요: {num_items}개"
                )
                input_error = True
            
            # ✅ 응답값 유효성 확인
            elif any(r not in [0, 1] for r in response_list):
                st.error(f"❌ 학생 '{student_id}': 응답은 0 또는 1만 가능합니다")
                input_error = True
            
            else:
                students.append(StudentResponse(student_id=student_id, responses=response_list))
        
        except ValueError:
            st.error(
                f"❌ 학생 '{student_id}': 응답 형식이 잘못되었습니다. "
                f"(공백으로 구분된 숫자만 입력 가능)"
            )
            input_error = True
    
    # 추정 실행
    if st.button("🚀 능력 추정 실행", use_container_width=True):
        if not items:
            st.error("❌ 문항이 없습니다")
        elif not students:
            st.error("❌ 유효한 학생이 없습니다")
        elif input_error:
            st.error("❌ 입력 오류를 수정해주세요")
        else:
            try:
                with st.spinner("⏳ 능력값 추정 중..."):
                    results = estimate_multiple_students(items, students)
                    st.session_state.results = [
                        {
                            'student_id': r.student_id,
                            'theta': r.theta,
                            'se': r.se
                        }
                        for r in results
                    ]
                    st.success(f"✅ {len(results)}명의 학생 추정 완료!")
            except Exception as e:
                st.error(f"❌ 오류 발생: {str(e)}")
    
    # 결과 표시
    if st.session_state.results:
        st.subheader("📊 추정 결과")
        
        df_results = pd.DataFrame(st.session_state.results)
        st.dataframe(
            df_results,
            use_container_width=True,
            hide_index=True
        )
        
        # 차트
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(
                draw_student_distribution(st.session_state.results),
                use_container_width=True
            )
        
        with col2:
            st.plotly_chart(
                draw_scatter_plot(st.session_state.results),
                use_container_width=True
            )
        
        # 통계
        st.subheader("📈 통계 정보")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "평균 능력값",
                f"{df_results['theta'].mean():.3f}"
            )
        
        with col2:
            st.metric(
                "표준편차",
                f"{df_results['theta'].std():.3f}"
            )
        
        with col3:
            st.metric(
                "최고 능력값",
                f"{df_results['theta'].max():.3f}"
            )
        
        with col4:
            st.metric(
                "최저 능력값",
                f"{df_results['theta'].min():.3f}"
            )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 📉 문항 분석
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

elif page == "📉 문항 분석":
    st.header("📉 문항 특성곡선 (ICC)")
    
    st.markdown("""
    IRT 문항 특성곡선(Item Characteristic Curve)은 학생의 능력값(θ)에 따른 정답 확률을 보여줍니다.
    """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        a = st.slider("a (난이도 구분도)", 0.1, 3.0, 1.0)
    
    with col2:
        b = st.slider("b (난이도)", -3.0, 3.0, 0.0)
    
    with col3:
        c = st.slider("c (추측도)", 0.0, 0.5, 0.2)
    
    # ICC 곡선
    st.plotly_chart(
        draw_icc_curve(a, b, c),
        use_container_width=True
    )
    
    # 파라미터 설명
    col1, col2 = st.columns(2)
    
    with col1:
        st.info(f"""
        **📊 파라미터 설정값**
        - a (난이도 구분도): {a:.2f}
        - b (난이도): {b:.2f}
        - c (추측도): {c:.2f}
        """)
    
    with col2:
        # 특정 능력값에서의 확률
        theta_test = st.number_input(
            "테스트할 능력값 (θ)",
            min_value=-4.0,
            max_value=4.0,
            value=0.0,
            step=0.1
        )
        
        prob = threepl_probability(theta_test, a, b, c)
        
        st.success(f"""
        **θ = {theta_test:.2f}일 때**
        
        정답 확률: **{prob:.4f}** ({prob*100:.2f}%)
        """)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 📊 성능 메트릭
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

elif page == "📊 성능 메트릭":
    st.header("📊 API 성능 메트릭")
    
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=2)
        if response.status_code == 200:
            stats = response.json()
            
            # 메트릭 표시
            draw_api_metrics()
            
            # 상세 정보
            st.subheader("📈 상세 메트릭")
            st.json(stats)
        else:
            st.error("메트릭을 조회할 수 없습니다")
    except:
        st.error("API 서버에 연결할 수 없습니다")
    
    # 새로고침 버튼
    if st.button("🔄 새로고침", use_container_width=True):
        st.rerun()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 📋 로그 뷰어
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

elif page == "📋 로그 뷰어":
    st.header("📋 로그 뷰어")
    
    log_type = st.radio(
        "로그 타입 선택",
        ["일반 로그", "에러 로그"]
    )
    
    num_lines = st.slider(
        "표시할 라인 수",
        min_value=10,
        max_value=200,
        value=50,
        step=10
    )
    
    log_content = read_logs(num_lines)
    
    st.code(log_content, language="log")
    
    # 다운로드 버튼
    if st.button("📥 로그 파일 다운로드", use_container_width=True):
        log_dir = Path("logs")
        log_files = sorted(log_dir.glob("irt_service_*.log"), reverse=True)
        
        if log_files:
            with open(log_files[0], 'r', encoding='utf-8') as f:
                log_data = f.read()
            
            st.download_button(
                label="📥 클릭하여 다운로드",
                data=log_data,
                file_name=f"logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 푸터
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.markdown("---")
st.markdown("""
<div style="text-align: center; color: gray; font-size: 12px;">
    <p>IRT 3PL 대시보드 v1.0 | 📚 Item Response Theory | 🔗 <a href="http://localhost:8000/docs">API 문서</a></p>
</div>
""", unsafe_allow_html=True)