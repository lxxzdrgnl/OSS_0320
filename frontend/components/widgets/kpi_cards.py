# frontend/components/kpi_cards.py
import streamlit as st


def render_kpi_cards(summary: dict):
    total_krw = summary.get("total_value_krw", 0)
    pnl_krw   = summary.get("profit_loss_krw", 0)
    pnl_pct   = summary.get("profit_loss_pct", 0)
    rate      = summary.get("exchange_rate", 0)
    count     = summary.get("holdings_count", 0)

    is_up    = pnl_pct >= 0
    pnl_cls  = "kpi-up" if is_up else "kpi-down"
    pnl_arrow = "▲" if is_up else "▼"
    pnl_sign  = "+" if is_up else ""

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">총 평가액</div>
            <div class="kpi-value">₩{total_krw:,.0f}</div>
            <div class="kpi-sub">&nbsp;</div>
        </div>""", unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">평가손익</div>
            <div class="kpi-value {pnl_cls}">
                {pnl_arrow} {pnl_sign}{pnl_pct:.2f}%
            </div>
            <div class="kpi-sub">{pnl_sign}₩{abs(pnl_krw):,.0f}</div>
        </div>""", unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">USD / KRW</div>
            <div class="kpi-value kpi-blue">{rate:,.1f}</div>
            <div class="kpi-sub">수출입은행</div>
        </div>""", unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">보유 종목</div>
            <div class="kpi-value">{count}</div>
            <div class="kpi-sub">종목</div>
        </div>""", unsafe_allow_html=True)
