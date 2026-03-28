# components/tabs/portfolio.py
"""포트폴리오 탭: 차트 + 보유종목 + 분석 + 종목 상세."""
import streamlit as st
import api_client
import ui
from components.widgets.chart_echarts import render_chart_echarts
from components.widgets.pie_chart     import render_holdings_pie, render_sector_pie

_PERIOD_OPTS = ["1d", "5d", "1mo", "3mo", "1y"]
_PERIOD_LBLS = {"1d": "1D", "5d": "1W", "1mo": "1M", "3mo": "3M", "1y": "1Y"}


def _render_chart_section(portfolio, prices, rate, selected_ticker):
    if st.session_state.get("chart_period") not in _PERIOD_OPTS:
        st.session_state["chart_period"] = "1d"

    with st.container(key="period_selector"):
        chosen = st.radio(
            "기간", _PERIOD_OPTS,
            index=_PERIOD_OPTS.index(st.session_state["chart_period"]),
            format_func=lambda x: _PERIOD_LBLS[x],
            label_visibility="collapsed", horizontal=True,
        )
    st.session_state["chart_period"] = chosen
    history = api_client.get_stock_history(selected_ticker, chosen)

    with st.container(border=True):
        st.markdown(
            f"<div style='margin-bottom:4px;'>"
            f"<span style='font-size:var(--font-lg);font-weight:700;"
            f"color:var(--text-primary);'>{selected_ticker}</span>"
            f"<span style='font-size:var(--font-xs);color:var(--text-muted);"
            f"margin-left:10px;'>USD · ₩{rate:,.1f}</span></div>",
            unsafe_allow_html=True,
        )
        sel_p         = next((p for p in portfolio if p["ticker"] == selected_ticker), None)
        target_prices = st.session_state.get("target_prices", {})
        _avg   = float(sel_p["avg_price_usd"]) if sel_p else None
        _tgt   = (float(target_prices[selected_ticker])
                  if selected_ticker in target_prices else None)

        render_chart_echarts(
            selected_ticker, history, rate,
            avg_price_usd=_avg, target_price_usd=_tgt, period=chosen,
        )


def _render_holdings_table(portfolio, prices, rate, selected_ticker):
    st.markdown('<p class="sec-title">보유 종목</p>', unsafe_allow_html=True)

    table = ui.HtmlTable(["티커", "수량", "평단가", "현재가", "평가액", "손익", "수익률"])
    for p in portfolio:
        px   = prices.get(p["ticker"], p["avg_price_usd"])
        pnl  = (px - p["avg_price_usd"]) * p["shares"]
        pnlp = ((px - p["avg_price_usd"]) / p["avg_price_usd"] * 100) if p["avg_price_usd"] else 0
        table.row(
            cells=[
                (p["ticker"],                   "font-weight:600;color:var(--text-primary);"),
                (f"{p['shares']:.2f}주",        "color:var(--text-muted);"),
                (f"${p['avg_price_usd']:,.2f}", "color:var(--text-muted);"),
                f"${px:,.2f}",
                f"₩{px * p['shares'] * rate:,.0f}",
                ui.pnl_span(pnl * rate),
                ui.pnl_span(pnlp, pct=True),
            ],
            selected=(p["ticker"] == selected_ticker),
        )
    table.render()


def _render_analysis(portfolio, prices):
    st.markdown('<p class="sec-title" style="margin-top:22px;">분석</p>',
                unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<p class="sec-label">종목별 비중</p>', unsafe_allow_html=True)
        with st.container(border=True):
            render_holdings_pie(portfolio, prices)

    with col2:
        st.markdown('<p class="sec-label">섹터별 비중</p>', unsafe_allow_html=True)
        with st.container(border=True):
            sectors = {}
            for p in portfolio:
                try:
                    sectors[p["ticker"]] = (
                        api_client.get_stock_info(p["ticker"]).get("sector") or "기타"
                    )
                except Exception:
                    sectors[p["ticker"]] = "기타"
            render_sector_pie(portfolio, prices, sectors)


def _render_detail_expander(portfolio, prices):
    with st.expander("종목 상세 정보 (섹터 · 배당 · PER · 52주)"):
        table = ui.HtmlTable(["티커", "섹터", "배당", "PER", "시총", "52주 고점", "52주 저점"])
        for p in portfolio:
            try:
                info  = api_client.get_stock_info(p["ticker"])
                sect  = info.get("sector") or "—"
                divy  = f"{info['dividend_yield']:.2f}%" if info.get("dividend_yield") else "—"
                pe    = f"{info['pe_ratio']:.1f}"        if info.get("pe_ratio")        else "—"
                mktcp = f"${info['market_cap']/1e9:.1f}B" if info.get("market_cap")    else "—"
                h52   = f"${info['week52_high']:,.2f}"   if info.get("week52_high")     else "—"
                l52   = f"${info['week52_low']:,.2f}"    if info.get("week52_low")      else "—"
            except Exception:
                sect = divy = pe = mktcp = h52 = l52 = "—"
            table.row([
                (p["ticker"], "font-weight:600;color:var(--text-primary);"),
                sect, divy, pe, mktcp, h52, l52,
            ])
        table.render()


# ── Public entry point ────────────────────────────────────────────────────────

def render_portfolio_tab(portfolio: list, tickers: list, prices: dict,
                         rate: float, selected_ticker: str) -> None:
    if not portfolio:
        st.markdown(
            "<div class='fin-card' style='text-align:center;padding:52px 20px;margin-top:16px;'>"
            "<div style='font-size:26px;margin-bottom:10px;'>📭</div>"
            "<div style='font-size:var(--font-md);font-weight:500;"
            "color:var(--text-secondary);margin-bottom:6px;'>포트폴리오가 비어있습니다</div>"
            "<div style='font-size:var(--font-base);color:var(--text-muted);'>"
            "거래 탭 → 포지션 관리에서 종목을 추가하세요</div></div>",
            unsafe_allow_html=True,
        )
        return

    _render_chart_section(portfolio, prices, rate, selected_ticker)
    _render_holdings_table(portfolio, prices, rate, selected_ticker)
    _render_analysis(portfolio, prices)
    _render_detail_expander(portfolio, prices)
