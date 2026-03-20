# frontend/app.py
import sys
import os

# Ensure frontend/ is on path so relative imports work when run as
# `uv run streamlit run frontend/app.py` from project root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
import pandas as pd

import api_client

st.set_page_config(
    page_title="🌌 Portfolio Dashboard",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Styles + components (created in Task 7 — safe to import now with try/except)
try:
    from styles.aurora import inject_aurora_css
    inject_aurora_css()
except ImportError:
    pass

try:
    from components.sidebar import render_sidebar
    render_sidebar()
except ImportError:
    with st.sidebar:
        st.info("Sidebar loading...")

try:
    from components.kpi_cards import render_kpi_cards
except ImportError:
    render_kpi_cards = None

try:
    from components.chart import render_chart
except ImportError:
    render_chart = None

# ─── Main area ──────────────────────────────────────────────────────────────
st.markdown("## 🌌 Portfolio Dashboard")

try:
    summary = api_client.get_portfolio_summary()
    portfolio = api_client.get_portfolio()

    if render_kpi_cards:
        render_kpi_cards(summary)

    if portfolio:
        col_select, col_period = st.columns([3, 1])
        with col_select:
            selected_ticker = st.selectbox(
                "차트 종목 선택",
                [p["ticker"] for p in portfolio],
                key="chart_ticker",
            )
        with col_period:
            period = st.radio("기간", ["1wk", "1mo", "3mo", "1y"], index=1)

        history = api_client.get_stock_history(selected_ticker, period)
        exchange = api_client.get_exchange_rate()

        if render_chart:
            render_chart(selected_ticker, history, exchange["rate"])

        # ─── Holdings table ───────────────────────────────────────────────
        st.markdown("---")
        st.markdown("**📋 보유 종목 현황**")
        rate = exchange["rate"]
        rows = []
        for p in portfolio:
            try:
                price_data = api_client.get_stock_price(p["ticker"])
                price_usd = price_data["price_usd"]
                price_krw = price_data["price_krw"]
                cost_krw = p["avg_price_usd"] * rate * p["shares"]
                value_krw = price_krw * p["shares"]
                pnl_krw = value_krw - cost_krw
                pnl_pct = (pnl_krw / cost_krw * 100) if cost_krw else 0
                rows.append({
                    "티커": p["ticker"],
                    "수량": p["shares"],
                    "현재가(USD)": f"${price_usd:,.2f}",
                    "현재가(KRW)": f"₩{price_krw:,.0f}",
                    "평가액(KRW)": f"₩{value_krw:,.0f}",
                    "평가손익(KRW)": f"₩{pnl_krw:,.0f}",
                    "수익률": f"{pnl_pct:+.2f}%",
                })
            except Exception:
                rows.append({
                    "티커": p["ticker"], "수량": p["shares"],
                    "현재가(USD)": "조회 실패", "현재가(KRW)": "-",
                    "평가액(KRW)": "-", "평가손익(KRW)": "-", "수익률": "-",
                })
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("👈 사이드바에서 종목을 추가해주세요.")

except Exception as e:
    st.error(
        f"**백엔드 연결 오류:** {e}\n\n"
        "백엔드 실행 명령:\n"
        "```bash\nuv run fastapi dev backend/main.py\n```"
    )
