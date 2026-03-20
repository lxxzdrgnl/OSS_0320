# 미국 주식 + 환율 연계 포트폴리오 대시보드

FastAPI + Streamlit + SQLite 기반 핀테크 포트폴리오 대시보드

## 기술 스택
- Backend: FastAPI + SQLAlchemy + yfinance
- Frontend: Streamlit + Plotly (Aurora/Glassmorphism UI)
- DB: SQLite

## 실행 방법

### 1. 환경변수 설정
```bash
cp .env.example .env
# .env에 EXIM_API_KEY 입력
```

### 2. Backend 실행
```bash
cd backend
uv sync
uv run fastapi dev main.py
# → http://localhost:8000/docs
```

### 3. Frontend 실행 (새 터미널)
```bash
cd frontend
uv sync
uv run streamlit run app.py
# → http://localhost:8501
```

## Docker로 실행 (원클릭)
```bash
cp .env.example .env
# .env에 EXIM_API_KEY 입력 후:
docker compose up --build
```
- Backend: http://localhost:8000/docs
- Frontend: http://localhost:8501

## 환율 API
한국수출입은행 환율정보 API
