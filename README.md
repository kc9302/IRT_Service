# IRT 3PL 서비스 (Item Response Theory - 3 Parameter Logistic Model)

문항반응이론(IRT) 3모수 로지스틱 모형을 기반으로 학생 능력 추정 및 정답 확률 예측을 수행하는 REST API 서비스입니다.

## 📋 목차

- [개요](#개요)
- [주요 기능](#주요-기능)
- [설치 및 실행](#설치-및-실행)
- [프로젝트 구조](#프로젝트-구조)
- [사용 예제](#사용-예제)
- [API 문서](#api-문서)
- [테스트](#테스트)
- [기술 스택](#기술-스택)

---

## 개요

문항반응이론(Item Response Theory, IRT)은 학생의 능력(θ)과 정답 확률의 관계를 수학적으로 모델링합니다. 3PL 모형은 다음 파라미터를 사용합니다:

- **a (난이도 구분도, Discrimination)**: 문항이 학생의 능력을 얼마나 잘 구분하는가
- **b (난이도, Difficulty)**: 문항의 난이도 (높을수록 어려움)
- **c (추측도, Guessing)**: 무작위 정답 확률 (선택지가 4개면 ~0.25)

### 3PL 모형 공식

```
P(correct|θ) = c + (1-c) / (1 + exp(-a(θ-b)))
```

---

## 주요 기능

✅ **학생 능력 추정 (MAP 방식)**
- MAP (Maximum A Posteriori) 기반 능력 추정
- Fisher Information을 이용한 표준오차 계산
- 단일/대량 학생 처리

✅ **정답 확률 예측**
- 특정 능력값에서 각 문항별 정답 확률 계산
- 벡터화 연산으로 고속 처리

✅ **REST API** (⚠️ `api/` 코드가 아직 이 저장소에 없습니다. 아래 서버 실행과 REST 예제는 `api/rest.py`가 추가된 뒤 동작합니다.)
- FastAPI 기반 구현
- 자동 문서화 (Swagger UI)
- 요청/응답 검증 (Pydantic)

✅ **포괄적 테스트**
- 24개 단위 테스트
- 확률 계산, 능력 추정 검증
- 표준오차를 정보량의 정의(수치 미분)와 대조
- 테스트 커버리지 분석

---

## 설치 및 실행

### 1️⃣ 사전 요구사항

- Python 3.9+
- pip

### 2️⃣ 환경 설정

```bash
# 가상 환경 생성
python -m venv .venv

# 가상 환경 활성화
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

### 3️⃣ 의존성 설치

```bash
pip install -r requirements.txt
```

### 4️⃣ 서버 실행

> ⚠️ `api/rest.py`가 아직 저장소에 없어 지금은 서버가 시작되지 않습니다. Python에서 `irt_core`를 직접 쓰는 방법은 동작합니다.

```bash
# 개발 모드 (자동 재로드)
python main.py

# 또는 직접 실행
uvicorn api.rest:app --reload --host 0.0.0.0 --port 8000
```

서버가 실행되면:
- 🌐 API 엔드포인트: `http://localhost:8000`
- 📖 API 문서 (Swagger): `http://localhost:8000/docs`
- 📘 ReDoc: `http://localhost:8000/redoc`

---

## 프로젝트 구조

```
irt_service/
├── irt_core/                      # IRT 핵심 로직
│   ├── __init__.py
│   ├── data_models.py            # Pydantic 데이터 모델
│   ├── probability.py            # 정답 확률 계산
│   ├── estimation.py             # 능력 추정
│   └── utils.py                  # 유틸리티 함수
│
├── api/                           # FastAPI REST API
│   ├── __init__.py
│   └── rest.py                   # API 엔드포인트
│
├── tests/                         # 단위 테스트
│   ├── __init__.py
│   ├── test_probability.py       # 확률 계산 테스트
│   └── test_estimation.py        # 능력 추정 테스트
│
├── main.py                        # 애플리케이션 진입점
├── requirements.txt               # 의존성
├── pyproject.toml                # Pytest 설정
└── README.md                      # 이 파일
```

---

## 사용 예제

### Python에서 직접 사용

#### 📌 예제 1: 단일 학생 능력 추정

```python
from irt_core import (
    ItemParameter,
    estimate_student_ability
)

# 문항 파라미터 정의
items = [
    ItemParameter(item_id="item_001", a=1.5, b=-1.0, c=0.2),
    ItemParameter(item_id="item_002", a=1.0, b=0.0, c=0.25),
    ItemParameter(item_id="item_003", a=0.8, b=1.0, c=0.2),
]

# 학생 응답 (0: 오답, 1: 정답)
responses = [1, 1, 0]

# 능력 추정
theta, se = estimate_student_ability(items, responses)
print(f"추정된 능력값: θ = {theta:.3f} (표준오차: {se:.3f})")
# 출력: 추정된 능력값: θ = 0.179 (표준오차: 1.485)
```

#### 📌 예제 2: 여러 학생 일괄 추정

```python
from irt_core import (
    ItemParameter,
    StudentResponse,
    estimate_multiple_students
)

items = [
    ItemParameter(item_id="item_001", a=1.5, b=-1.0, c=0.2),
    ItemParameter(item_id="item_002", a=1.0, b=0.0, c=0.25),
]

students = [
    StudentResponse(student_id="s001", responses=[1, 1]),
    StudentResponse(student_id="s002", responses=[0, 0]),
    StudentResponse(student_id="s003", responses=[1, 0]),
]

# 일괄 추정
results = estimate_multiple_students(items, students)

for result in results:
    print(f"{result.student_id}: θ={result.theta:.3f}, SE={result.se:.3f}")
# 출력:
# s001: θ=0.389, SE=1.748
# s002: θ=-1.011, SE=1.473
# s003: θ=-0.192, SE=1.503
# 문항이 2개뿐이라 표준오차가 크다. 문항이 늘면 줄어든다.
```

#### 📌 예제 3: 정답 확률 계산

```python
from irt_core import (
    ItemParameter,
    threepl_probability,
    compute_probability_for_items
)

items = [
    ItemParameter(item_id="item_001", a=1.5, b=0.0, c=0.2),
    ItemParameter(item_id="item_002", a=1.0, b=1.0, c=0.25),
]

# 단일 문항 확률 계산
theta = 0.5
prob = threepl_probability(theta, a=1.5, b=0.0, c=0.2)
print(f"θ=0.5일 때 정답 확률: {prob:.3f}")
# 출력: θ=0.5일 때 정답 확률: 0.743

# 모든 문항의 확률 계산
results = compute_probability_for_items(theta, items)
for result in results:
    print(f"{result.item_id}: P={result.probability:.3f}")
# 출력:
# item_001: P=0.743
# item_002: P=0.533
```

### REST API 사용

#### 📌 API 예제 1: 능력 추정 요청

**요청:**
```bash
curl -X POST "http://localhost:8000/estimate_ability" \
  -H "Content-Type: application/json" \
  -d '{
    "item_params": [
      {"item_id": "item_001", "a": 1.5, "b": -1.0, "c": 0.2},
      {"item_id": "item_002", "a": 1.0, "b": 0.0, "c": 0.25}
    ],
    "student_responses": [
      {"student_id": "s001", "responses": [1, 1]},
      {"student_id": "s002", "responses": [0, 0]},
      {"student_id": "s003", "responses": [1, 0]}
    ]
  }'
```

**응답:**
```json
{
  "results": [
    {
      "student_id": "s001",
      "theta": 0.389,
      "se": 1.748
    },
    {
      "student_id": "s002",
      "theta": -1.011,
      "se": 1.473
    },
    {
      "student_id": "s003",
      "theta": -0.192,
      "se": 1.503
    }
  ]
}
```

#### 📌 API 예제 2: 정답 확률 예측

**요청:**
```bash
curl -X POST "http://localhost:8000/predict_probability" \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "s001",
    "theta": 0.5,
    "item_params": [
      {"item_id": "item_001", "a": 1.5, "b": 0.0, "c": 0.2},
      {"item_id": "item_002", "a": 1.0, "b": 1.0, "c": 0.25}
    ]
  }'
```

**응답:**
```json
{
  "student_id": "s001",
  "results": [
    {
      "student_id": "s001",
      "item_id": "item_001",
      "probability": 0.743
    },
    {
      "student_id": "s001",
      "item_id": "item_002",
      "probability": 0.533
    }
  ]
}
```

---

## API 문서

### 엔드포인트 목록

#### 1. 헬스 체크
```
GET /health
```

**응답:**
```json
{
  "status": "healthy",
  "service": "IRT 3PL"
}
```

---

#### 2. 여러 학생 능력 추정
```
POST /estimate_ability
```

**요청 Body:**
```json
{
  "item_params": [
    {
      "item_id": "string",
      "a": 0.0,
      "b": 0.0,
      "c": 0.0
    }
  ],
  "student_responses": [
    {
      "student_id": "string",
      "responses": [0, 1, 1, 0, 1]
    }
  ]
}
```

**응답:**
```json
{
  "results": [
    {
      "student_id": "string",
      "theta": 0.123,
      "se": 0.234
    }
  ]
}
```

---

#### 3. 정답 확률 예측
```
POST /predict_probability
```

**요청 Body:**
```json
{
  "student_id": "string",
  "theta": 0.5,
  "item_params": [
    {
      "item_id": "string",
      "a": 1.5,
      "b": 0.0,
      "c": 0.2
    }
  ]
}
```

**응답:**
```json
{
  "student_id": "string",
  "results": [
    {
      "student_id": "string",
      "item_id": "string",
      "probability": 0.743
    }
  ]
}
```

---

#### 4. 단일 확률 계산 (간편 엔드포인트)
```
GET /probability/{theta}?a=1.5&b=0.0&c=0.2
```

**응답:**
```json
{
  "theta": 0.5,
  "a": 1.5,
  "b": 0.0,
  "c": 0.2,
  "probability": 0.743
}
```

---

## POST 요청 보내기

서버 실행 후 다음 4가지 방법으로 POST 요청을 보낼 수 있습니다.

### 방법 1️⃣: Swagger UI (가장 쉬움)

1. 서버 실행:
```bash
uvicorn api.rest:app --reload --host 0.0.0.0 --port 8000
```

2. 브라우저에서 열기:
```
http://localhost:8000/docs
```

3. API 엔드포인트 선택 → "Try it out" 클릭 → JSON 입력 → "Execute" 클릭

---

### 방법 2️⃣: curl (PowerShell)

```bash
curl -X POST "http://localhost:8000/estimate_ability" `
  -H "Content-Type: application/json" `
  -d '{
    "item_params": [
      {"item_id": "item_001", "a": 1.5, "b": -1.0, "c": 0.2},
      {"item_id": "item_002", "a": 1.0, "b": 0.0, "c": 0.25},
      {"item_id": "item_003", "a": 0.8, "b": 1.0, "c": 0.2}
    ],
    "student_responses": [
      {"student_id": "s001", "responses": [1, 1, 0]},
      {"student_id": "s002", "responses": [0, 0, 1]},
      {"student_id": "s003", "responses": [1, 0, 1]}
    ]
  }'
```

---

### 방법 3️⃣: Python requests (추천)

**test_api.py** 파일 생성:

````python
import requests
import json

# 서버 주소
BASE_URL = "http://localhost:8000"

# 📌 예제 1: 여러 학생 능력 추정
print("=" * 50)
print("1️⃣ 여러 학생 능력 추정")
print("=" * 50)

payload = {
    "item_params": [
        {"item_id": "item_001", "a": 1.5, "b": -1.0, "c": 0.2},
        {"item_id": "item_002", "a": 1.0, "b": 0.0, "c": 0.25},
        {"item_id": "item_003", "a": 0.8, "b": 1.0, "c": 0.2}
    ],
    "student_responses": [
        {"student_id": "s001", "responses": [1, 1, 0]},
        {"student_id": "s002", "responses": [0, 0, 1]},
        {"student_id": "s003", "responses": [1, 0, 1]}
    ]
}

response = requests.post(f"{BASE_URL}/estimate_ability", json=payload)
print(f"상태 코드: {response.status_code}")
print("응답:")
print(json.dumps(response.json(), indent=2, ensure_ascii=False))

# 📌 예제 2: 정답 확률 예측
print("\n" + "=" * 50)
print("2️⃣ 정답 확률 예측")
print("=" * 50)

payload = {
    "student_id": "s001",
    "theta": 0.5,
    "item_params": [
        {"item_id": "item_001", "a": 1.5, "b": 0.0, "c": 0.2},
        {"item_id": "item_002", "a": 1.0, "b": 1.0, "c": 0.25}
    ]
}

response = requests.post(f"{BASE_URL}/predict_probability", json=payload)
print(f"상태 코드: {response.status_code}")
print("응답:")
print(json.dumps(response.json(), indent=2, ensure_ascii=False))

# 📌 예제 3: 간단한 확률 계산
print("\n" + "=" * 50)
print("3️⃣ 간단한 확률 계산")
print("=" * 50)

response = requests.get(
    f"{BASE_URL}/probability/0.5",
    params={"a": 1.5, "b": 0.0, "c": 0.2}
)
print(f"상태 코드: {response.status_code}")
print("응답:")
print(json.dumps(response.json(), indent=2, ensure_ascii=False))

# 📌 예제 4: 헬스 체크
print("\n" + "=" * 50)
print("4️⃣ 헬스 체크")
print("=" * 50)

response = requests.get(f"{BASE_URL}/health")
print(f"상태 코드: {response.status_code}")
print("응답:")
print(json.dumps(response.json(), indent=2, ensure_ascii=False))
````

---

## 테스트

### 테스트 실행

```bash
# 모든 테스트 실행
pytest tests/ -v

# 특정 테스트 파일만 실행
pytest tests/test_probability.py -v
pytest tests/test_estimation.py -v

# 테스트 커버리지 분석
pytest tests/ --cov=irt_core --cov-report=html

# 커버리지 리포트 보기
# htmlcov/index.html 열기
```

### 테스트 결과

```
tests/test_estimation.py::TestEstimation::test_estimate_single_student_valid PASSED
tests/test_estimation.py::TestEstimation::test_estimate_theta_range PASSED
tests/test_estimation.py::TestEstimation::test_item_response_mismatch PASSED
tests/test_estimation.py::TestEstimation::test_empty_items PASSED
tests/test_estimation.py::TestEstimation::test_estimate_multiple_students PASSED
tests/test_estimation.py::TestEstimation::test_all_correct_responses PASSED
tests/test_estimation.py::TestEstimation::test_all_wrong_responses PASSED
tests/test_estimation.py::TestEstimation::test_standard_error_validity PASSED
tests/test_estimation.py::TestEstimation::test_consistent_estimates PASSED
tests/test_estimation.py::TestEstimation::test_standard_error_matches_definition[0.0-items0] PASSED
tests/test_estimation.py::TestEstimation::test_standard_error_matches_definition[0.2-items1] PASSED
tests/test_estimation.py::TestEstimation::test_standard_error_matches_definition[2.0-items2] PASSED
tests/test_estimation.py::TestEstimation::test_standard_error_2pl_known_value PASSED

tests/test_probability.py::TestProbability::test_probability_range PASSED
tests/test_probability.py::TestProbability::test_probability_at_difficulty_point PASSED
tests/test_probability.py::TestProbability::test_probability_at_extreme_low_theta PASSED
tests/test_probability.py::TestProbability::test_probability_at_extreme_high_theta PASSED
tests/test_probability.py::TestProbability::test_probability_monotonicity PASSED
tests/test_probability.py::TestProbability::test_discrimination_effect PASSED
tests/test_probability.py::TestProbability::test_difficulty_shift PASSED
tests/test_probability.py::TestProbability::test_guessing_floor PASSED
tests/test_probability.py::TestProbability::test_vectorized_vs_scalar PASSED
tests/test_probability.py::TestProbability::test_probability_matrix PASSED
tests/test_probability.py::TestProbability::test_compute_probability_for_items PASSED

================== 24 passed ==================
```

---

## 기술 스택

| 영역 | 기술 |
|------|------|
| **언어** | Python 3.9+ |
| **웹 프레임워크** | FastAPI |
| **WSGI 서버** | Uvicorn |
| **데이터 검증** | Pydantic V2 |
| **수치 계산** | NumPy, SciPy |
| **IRT** | girth (0.8.0) |
| **테스트** | Pytest |
| **데이터 분석** | Pandas |
| **시각화** | Matplotlib |

---

## 핵심 개념

### 3PL 모형의 특징

1. **난이도 구분도 (a)**
   - a > 1.5: 높은 구분력 (가파른 곡선)
   - a ≈ 1.0: 보통 구분력
   - a < 0.5: 낮은 구분력 (완만한 곡선)

2. **난이도 (b)**
   - 학생의 능력값이 b일 때, 정답 확률이 최대 상승률을 보임
   - 높은 b: 어려운 문항
   - 낮은 b: 쉬운 문항

3. **추측도 (c)**
   - 일반적으로 객관식 선택지 수의 역수 (4지선다형 ≈ 0.25)
   - θ → -∞일 때 P(correct) → c

### 능력 추정 (MAP)

Maximum A Posteriori (MAP) 방식:
- 사전 분포: 표준정규분포 N(0, 1)
- 우도함수: 학생의 응답 패턴
- 사후분포: 관찰된 응답을 바탕으로 갱신된 θ 분포

---

## 참고 자료

- [IRT 개론](https://en.wikipedia.org/wiki/Item_response_theory)
- [girth 라이브러리](https://eribean.github.io/girth/)
- [FastAPI 문서](https://fastapi.tiangolo.com/)

---

## 라이선스

MIT License

---

## 문의

이슈 또는 질문이 있으시면 이슈 트래커를 통해 등록해주세요.

---

## 🔍 로깅 및 모니터링

### 로그 파일

서버 실행 시 자동으로 `logs/` 디렉토리에 로그가 저장됩니다:

```
logs/
├── irt_service_20250101.log       # 일반 로그
└── irt_service_error_20250101.log # 에러 로그만
```

**로그 회전 설정:**
- 파일 크기: 10MB 초과 시 자동 회전
- 유지 파일: 최대 5개

### 로그 레벨

```python
# irt_core/logging_config.py에서 설정
DEBUG   # 개발 디버깅 정보
INFO    # 일반 정보 (기본값)
WARNING # 경고 메시지
ERROR   # 에러 메시지
```

### 로그 예시

```
[2025-01-15 10:30:45] INFO     - 🔵 요청 시작 | Request ID: abc123 | 메서드: POST | 엔드포인트: /estimate_ability | 클라이언트: 127.0.0.1
[2025-01-15 10:30:45] INFO     - 📊 능력 추정 요청 - 학생 수: 3
[2025-01-15 10:30:45] INFO     - 📊 API 요청 | Endpoint: /estimate_ability | Method: POST | Status: 200 | 응답시간: 45.23ms
[2025-01-15 10:30:45] INFO     - ✅ 요청 완료 | Request ID: abc123 | 상태: 200 | 응답시간: 45.23ms
```

### 로그 파일 확인

#### 📖 로그 파일 읽기

**Windows PowerShell:**
```powershell
# 최신 로그 파일 확인
Get-Content logs/irt_service_*.log -Encoding UTF8 | Select-Object -Last 20

# 또는
cat logs/irt_service_*.log

# 에러 로그만 확인
cat logs/irt_service_error_*.log
```

**Linux/macOS:**
```bash
# 최신 로그 20줄 확인
tail -20 logs/irt_service_*.log

# 전체 로그 확인
cat logs/irt_service_*.log

# 실시간 로그 모니터링
tail -f logs/irt_service_*.log
```

**Python으로 읽기:**
```python
from pathlib import Path

# 최신 로그 파일 읽기
log_files = sorted(Path("logs").glob("irt_service_*.log"), reverse=True)

if log_files:
    with open(log_files[0], 'r', encoding='utf-8') as f:
        content = f.read()
        print(content)
        
    # 또는 마지막 10줄만
    with open(log_files[0], 'r', encoding='utf-8') as f:
        lines = f.readlines()
        for line in lines[-10:]:
            print(line.strip())
```

#### 📊 로그 통계

```bash
# 특정 로그 레벨별 개수 확인
grep -c "ERROR" logs/irt_service_*.log      # 에러 개수
grep -c "WARNING" logs/irt_service_*.log    # 경고 개수
grep -c "INFO" logs/irt_service_*.log       # 정보 메시지 개수
```

#### 🔍 특정 키워드로 검색

```bash
# 특정 학생의 로그 찾기
grep "s001" logs/irt_service_*.log

# 특정 엔드포인트 로그 찾기
grep "/estimate_ability" logs/irt_service_*.log

# 응답 시간이 긴 요청 찾기 (100ms 초과)
grep -E "[0-9]{3}\.[0-9]{2}ms" logs/irt_service_*.log
```

---

#### 예제: 로그 분석 스크립트

**analyze_logs.py:**

```python
import re
from pathlib import Path
from collections import defaultdict

# 로그 파일 읽기
log_files = sorted(Path("logs").glob("irt_service_*.log"), reverse=True)

if not log_files:
    print("로그 파일이 없습니다.")
    exit(1)

print(f"분석 중: {log_files[0]}")
print("=" * 60)

stats = defaultdict(int)
endpoints = defaultdict(list)
errors = []

with open(log_files[0], 'r', encoding='utf-8') as f:
    for line in f:
        # 레벨별 통계
        if "ERROR" in line:
            stats['ERROR'] += 1
            errors.append(line.strip())
        elif "WARNING" in line:
            stats['WARNING'] += 1
        elif "INFO" in line:
            stats['INFO'] += 1
        
        # 엔드포인트별 통계
        if "Endpoint:" in line:
            match = re.search(r'Endpoint: (\S+)', line)
            if match:
                endpoint = match.group(1)
                endpoints[endpoint].append(line.strip())

# 결과 출력
print("📊 로그 통계")
print("=" * 60)
print(f"INFO   메시지: {stats['INFO']}")
print(f"WARNING 메시지: {stats['WARNING']}")
print(f"ERROR  메시지: {stats['ERROR']}")

print("\n🔗 엔드포인트별 호출 횟수")
print("=" * 60)
for endpoint, logs in sorted(endpoints.items()):
    print(f"{endpoint}: {len(logs)} 회")

if errors:
    print("\n❌ 에러 메시지")
    print("=" * 60)
    for error in errors[:10]:  # 최대 10개
        print(error)
```

**실행:**
```bash
python analyze_logs.py
```

---

## 🎨 웹 대시보드

### 시작하기

**1️⃣ 필요한 패키지 설치:**
```bash
pip install streamlit plotly
```

**2️⃣ 서버 실행 (별도 터미널):**
```bash
python main.py
```

**3️⃣ 대시보드 실행:**
```bash
streamlit run dashboard.py
```

또는 PowerShell:
```powershell
streamlit run dashboard.py --logger.level=info
```

**4️⃣ 브라우저에서 열기:**
```
http://localhost:8501
```

---

### 📑 대시보드 메뉴

#### 🏠 홈
- API 서버 상태 확인
- 서비스 소개
- 빠른 시작 가이드

#### 📈 능력 추정
- **문항 파라미터 입력:**
  - a (난이도 구분도)
  - b (난이도)
  - c (추측도)

- **학생 응답 입력:**
  - 학생 ID
  - 응답 패턴 (0/1)

- **결과 분석:**
  - 능력값 분포도
  - 학생별 능력값 산점도
  - 통계 정보 (평균, 표준편차, 최대/최소)

#### 📉 문항 분석
- **IRT 문항 특성곡선 (ICC)**
  - 파라미터 인터랙티브 조정
  - 능력값에 따른 정답 확률
  - 특정 능력값에서의 확률 계산

#### 📊 성능 메트릭
- **API 요청 통계:**
  - 총 요청 수
  - 성공률
  - 평균 응답시간
  - 에러 수

#### 📋 로그 뷰어
- **로그 파일 확인:**
  - 일반 로그
  - 에러 로그
  - 최근 N줄 표시

- **다운로드:**
  - 로그 파일 다운로드 (TXT)

---

### 🎯 사용 예제

#### 예제 1: 학생 능력값 추정

1. 왼쪽 메뉴에서 "📈 능력 추정" 클릭
2. 문항 파라미터 설정:
   - 문항 1: a=1.5, b=-1.0, c=0.2
   - 문항 2: a=1.0, b=0.0, c=0.25
   - 문항 3: a=0.8, b=1.0, c=0.2
3. 학생 응답 입력:
   - 학생 s001: 1 1 0 (첫 두 문항 정답, 세 번째 오답)
   - 학생 s002: 0 0 1
   - 학생 s003: 1 0 1
4. "🚀 능력 추정 실행" 버튼 클릭
5. 결과 확인:
   - 분포도
   - 산점도
   - 통계 정보

#### 예제 2: 문항 특성곡선 분석

1. "📉 문항 분석" 메뉴 클릭
2. 슬라이더로 파라미터 조정
3. 곡선 변화 관찰
4. 특정 능력값에서 확률 계산

---

### 💡 팁

- **자동 새로고침:** 왼쪽 상단의 재실행 버튼 또는 메뉴의 새로고침 버튼
- **전체 화면:** 우측 상단의 전체 화면 아이콘
- **로그 다운로드:** 로그 뷰어에서 직접 다운로드 가능
- **성능 모니터링:** 메트릭 페이지에서 실시간 확인

---

### 🎨 Streamlit 커스터마이징

```bash
# Streamlit 설정 파일 생성 (선택사항)
mkdir -p .streamlit
```

**.streamlit/config.toml:**
```toml
[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"

[client]
showErrorDetails = true
```

---
