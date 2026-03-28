# frontend/components/nav.py
import streamlit as st


def render_nav(portfolio: list, prices: dict, rate: float,
               exchange: dict, selected_ticker: str) -> None:
    """Left nav: exchange rate chip + holdings list (st.button — no page reload)."""
    st.markdown("<div class='sidebar-title'>My Portfolio</div>", unsafe_allow_html=True)

    cached_lbl = "캐시" if exchange.get("cached") else "실시간"
    st.markdown(
        f"<div class='rate-chip'>"
        f"<div class='rate-chip-label'>USD/KRW · {cached_lbl}</div>"
        f"<div class='rate-chip-value'>{rate:,.1f}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sec-label">보유 종목</div>', unsafe_allow_html=True)

    if not portfolio:
        st.caption("거래 탭에서 종목을 추가하세요.")
        return

    for item in portfolio:
        is_sel  = item["ticker"] == selected_ticker
        cur_px  = prices.get(item["ticker"], item["avg_price_usd"])
        pnl_krw = (cur_px - item["avg_price_usd"]) * item["shares"] * rate
        pnlp    = ((cur_px - item["avg_price_usd"]) / item["avg_price_usd"] * 100) \
                  if item["avg_price_usd"] else 0
        sign    = "+" if pnlp >= 0 else ""
        ksign   = "+" if pnl_krw >= 0 else ""

        label = (
            f"{item['ticker']}  {sign}{pnlp:.1f}%\n"
            f"{item['shares']}주 · {ksign}₩{abs(pnl_krw):,.0f}"
        )

        if st.button(
            label,
            key=f"nav_{item['ticker']}",
            type="primary" if is_sel else "secondary",
            use_container_width=True,
        ):
            st.session_state["chart_ticker_val"] = item["ticker"]
            st.session_state["_goto_portfolio"] = True
            st.rerun()
