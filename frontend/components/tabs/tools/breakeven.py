# components/tools/breakeven.py
import streamlit as st
import ui
from ._shared import dual_rate_rows


def render_breakeven(portfolio: list[dict], prices: dict[str, float],
                     rate: float, purchase_rates: dict[str, float] = {}):
    ui.section_title("손익분기 계산기")
    tickers = [p["ticker"] for p in portfolio]
    if not tickers:
        st.caption("포트폴리오에 종목을 추가하세요.")
        return

    st.session_state.setdefault("be_ticker", tickers[0])

    with st.container(border=True):
        sel       = st.selectbox("종목", tickers, key="be_ticker", label_visibility="collapsed")
        p         = next((x for x in portfolio if x["ticker"] == sel), None)
        avg_price = float(p["avg_price_usd"]) if p else 0.0
        shares    = float(p["shares"])        if p else 0.0
        cur_price = float(prices.get(sel, 0)) if p else 0.0
        buy_rate  = purchase_rates.get(sel)

        ui.info_strip([
            ("매수 평단가", f"${avg_price:,.2f}"),
            ("보유 수량",   f"{shares:.2f}주"),
            ("현재가",      f"${cur_price:,.2f}"),
            ("현재 환율",   f"₩{rate:,.0f}"),
            *([("매수 환율", f"₩{buy_rate:,.0f}")] if buy_rate else []),
        ])

        fee_pct = st.number_input(
            "수수료 (%)", min_value=0.0, max_value=5.0, value=0.25, step=0.01,
            help="매수+매도 수수료 합계",
        )

        fee_amount = avg_price * shares * (fee_pct / 100)
        breakeven  = avg_price + (fee_amount / shares) if shares else 0
        gap        = breakeven - cur_price
        achieved   = cur_price >= breakeven
        status     = "달성 ✓" if achieved else f"{(gap / cur_price * 100) if cur_price else 0:+.1f}% 부족"

        ui.divider("계산 결과")
        ui.result_grid([
            *dual_rate_rows("손익분기 가격", breakeven, cur_rate=rate, buy_rate=buy_rate),
            ("현재가 대비",
             f"{'+'if gap<=0 else ''}${abs(gap):,.2f}", status,
             f"color:{ui.pnl_color(-gap)};"),
            ("수수료 비용", f"${fee_amount:,.2f}", "", "color:var(--text-muted);"),
        ])
