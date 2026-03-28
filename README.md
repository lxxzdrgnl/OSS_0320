# 미국 주식 포트폴리오 대시보드

FastAPI + Streamlit + SQLite 기반 미국 주식 포트폴리오 트래커. 실시간 주가/환율 연동, 매수·매도 관리, 수익률 분석 기능 제공.

![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=flat-square&logo=sqlite&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white)
![yfinance](https://img.shields.io/badge/yfinance-0.2-6001D2?style=flat-square&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)
![uv](https://img.shields.io/badge/uv-package%20manager-DE5FE9?style=flat-square&logoColor=white)

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI 0.115 (Python) |
| Frontend | Streamlit 1.40 |
| Language | Python 3.11 |
| Styling | CSS Design Tokens + IBM Plex Sans |
| Database | SQLite 3 + SQLAlchemy 2.0 ORM |
| Stock data | yfinance |
| Exchange rate | 한국수출입은행 API |
| Charts | Apache ECharts |
| Package manager | uv (unified frontend + backend) |
| Deployment | Docker Compose |

## 주요 기능

- **포트폴리오 탭** — ECharts 캔들스틱 차트 (평단가·목표가 라인), 보유종목 테이블, 종목별/섹터별 파이차트
- **거래 탭** — 매수/매도 폼, 거래 이력 + FIFO 실현손익 계산
- **도구 탭** — 물타기 시뮬레이터, 손익분기 계산기, 목표가 설정, 환율 감도 분석
- **실시간 데이터** — yfinance 주가, 수출입은행 USD/KRW 환율 (캐싱)

환율 데이터는 [공공데이터포털](https://www.data.go.kr/data/3068846/openapi.do)에서 제공하는 한국수출입은행 환율 정보 API를 활용합니다.


## 프로젝트 구조

```
.
├── pyproject.toml          # 통합 의존성 관리 (프론트+백엔드)
├── uv.lock
├── docker-compose.yml
├── backend/
│   ├── main.py             # FastAPI 앱 + DB 초기화
│   ├── models.py           # SQLAlchemy 모델
│   ├── routers/            # portfolio, stocks, transactions
│   └── services/           # stock_service, fx_service
└── frontend/
    ├── app.py              # Streamlit 진입점
    ├── api_client.py
    ├── ui.py               # 공유 UI 빌더 (HtmlTable 등)
    ├── styles/main.css     # CSS Design Tokens + 전역 스타일
    └── components/
        ├── layout/nav.py   # 좌측 네비게이션
        ├── tabs/           # portfolio, positions, tx_history, tools/
        └── widgets/        # chart_echarts, kpi_cards, pie_chart
```

## 실행 방법

### Docker (권장)

```bash
cp .env.example .env
# .env에 EXIM_API_KEY 입력 후:
docker compose up --build
```

- Frontend: http://localhost:8501
- Backend API 문서: http://localhost:8000/docs

### 로컬 개발

```bash
# 의존성 설치 (루트에서 한 번만)
uv sync

# 터미널 1 — Backend
uv run fastapi dev backend/main.py

# 터미널 2 — Frontend
uv run streamlit run frontend/app.py
```

## 환경 변수

```env
EXIM_API_KEY=your_exim_bank_api_key_here  # 한국수출입은행 환율 API 키 (필수)
BACKEND_URL=http://localhost:8000          # 프론트 → 백엔드 URL
DB_PATH=./portfolio.db                     # SQLite 경로 (Docker: /data/portfolio.db)
LOG_LEVEL=INFO                             # DEBUG | INFO | WARNING
```

---

## Screenshots

| 메인 | 거래 |
|:---:|:---:|
| ![메인](screenshot/메인.png) | ![거래](screenshot/거래.png) |

| 거래 이력 | 도구 |
|:---:|:---:|
| ![거래이력](screenshot/거래이력.png) | ![도구](screenshot/도구.png) |
