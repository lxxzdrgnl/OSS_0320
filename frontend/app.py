# frontend/app.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
import api_client

st.set_page_config(page_title="Portfolio", page_icon="📊", layout="wide")

from styles.aurora import inject_aurora_css
inject_aurora_css()

from components.layout.nav          import render_nav
from components.widgets.kpi_cards   import render_kpi_cards
from components.tabs.portfolio      import render_portfolio_tab
from components.tabs.positions      import render_positions
from components.tabs.tx_history     import render_tx_history
from components.tabs.tools          import (render_averaging_down, render_breakeven,
                                            render_target_price, render_fx_sensitivity)


# ── 데이터 로딩 ──────────────────────────────────────────────────────────────
try:
    summary   = api_client.get_portfolio_summary()
    portfolio = api_client.get_portfolio()
    exchange  = api_client.get_exchange_rate()
    rate      = exchange["rate"]
except Exception as e:
    st.error(f"**백엔드 연결 오류:** {e}\n\n```bash\nuv run fastapi dev backend/main.py\n```")
    st.stop()

tickers = [p["ticker"] for p in portfolio]

# ── 현재가 조회 ──────────────────────────────────────────────────────────────
prices: dict[str, float] = {}
price_errors: list[str]  = []
for p in portfolio:
    try:
        prices[p["ticker"]] = api_client.get_stock_price(p["ticker"])["price_usd"]
    except Exception as e:
        prices[p["ticker"]] = p["avg_price_usd"]
        price_errors.append(f"{p['ticker']}: {e}")

# ── 거래 이력 + 매수 환율 ────────────────────────────────────────────────────
try:
    all_txns = api_client.get_transactions()
except Exception:
    all_txns = []

purchase_rates: dict[str, float] = {}
for t in tickers:
    buys = [tx for tx in all_txns
            if tx["ticker"] == t and tx["type"] == "BUY" and tx.get("exchange_rate")]
    if buys:
        w = sum(tx["shares"] for tx in buys)
        purchase_rates[t] = sum(tx["shares"] * tx["exchange_rate"] for tx in buys) / w

# ── 차트 종목 선택 ────────────────────────────────────────────────────────────
url_tk = st.query_params.get("chart_tk", "")
if url_tk and url_tk != st.session_state.get("_chart_tk_done") and url_tk in tickers:
    st.session_state["_chart_tk_done"] = url_tk
    st.session_state["chart_ticker_val"] = url_tk

selected_ticker = st.session_state.get("chart_ticker_val", tickers[0] if tickers else None)
if tickers and selected_ticker not in tickers:
    selected_ticker = tickers[0]


# ── 레이아웃 ─────────────────────────────────────────────────────────────────
col_nav, col_main = st.columns([1, 4], gap="large")

with col_nav:
    render_nav(portfolio, prices, rate, exchange, selected_ticker)

with col_main:
    st.markdown(
        "<div style='display:flex;align-items:center;justify-content:space-between;"
        "padding-bottom:14px;border-bottom:1px solid var(--border);margin-bottom:20px;'>"
        "<span class='page-title'>Portfolio Dashboard</span>"
        "<span style='font-size:var(--font-xs);color:var(--text-muted);'>"
        "yfinance · 수출입은행 API</span>"
        "</div>",
        unsafe_allow_html=True,
    )

    render_kpi_cards(summary)

    if price_errors:
        st.warning("현재가 조회 실패 (평단가로 대체됨):\n" + "\n".join(price_errors))

    # nav 선택 종목이 바뀌면 도구 탭 selectbox 동기화
    if selected_ticker and selected_ticker != st.session_state.get("_tools_last_nav"):
        st.session_state["_tools_last_nav"] = selected_ticker
        for _k in ("ad_ticker", "be_ticker", "tp_ticker"):
            st.session_state[_k] = selected_ticker

    tab_port, tab_tx, tab_tools = st.tabs(["포트폴리오", "거래", "도구"])

    if st.session_state.pop("_goto_portfolio", False):
        import streamlit.components.v1 as components
        _n = st.session_state.get("_goto_portfolio_n", 0) + 1
        st.session_state["_goto_portfolio_n"] = _n
        components.html(f"""<script>
        setTimeout(function() {{
            const tabs = window.parent.document.querySelectorAll('[data-baseweb="tab"]');
            if (tabs.length > 0) tabs[0].click();
        }}, 80);
        </script><!-- {_n} -->""", height=0)

    with tab_port:
        render_portfolio_tab(portfolio, tickers, prices, rate, selected_ticker)

    with tab_tx:
        sub_pos, sub_hist = st.tabs(["포지션 관리", "거래 이력"])
        with sub_pos:
            render_positions(portfolio, tickers, prices, rate)
        with sub_hist:
            render_tx_history(all_txns)

    with tab_tools:
        sub1, sub2, sub3, sub4 = st.tabs(["물타기", "손익분기", "목표가", "환율 감도"])
        with sub1:
            render_averaging_down(portfolio, prices, rate, purchase_rates)
        with sub2:
            render_breakeven(portfolio, prices, rate, purchase_rates)
        with sub3:
            render_target_price(portfolio, prices)
        with sub4:
            render_fx_sensitivity(portfolio, prices, rate)
