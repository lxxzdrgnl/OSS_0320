# components/tools/averaging_down.py
import streamlit as st
import ui
from ._shared import dual_rate_rows


def render_averaging_down(portfolio: list[dict], prices: dict[str, float],
                          rate: float, purchase_rates: dict[str, float] = {}):
    ui.section_title("물타기 시뮬레이터")
    tickers = [p["ticker"] for p in portfolio]
    if not tickers:
        st.caption("포트폴리오에 종목을 추가하세요.")
        return

    st.session_state.setdefault("ad_ticker", tickers[0])

    with st.container(border=True):
        sel = st.selectbox("종목", tickers, key="ad_ticker", label_visibility="collapsed")

        p          = next((x for x in portfolio if x["ticker"] == sel), None)
        cur_shares = float(p["shares"])        if p else 0.0
        cur_avg    = float(p["avg_price_usd"]) if p else 0.0
        cur_price  = float(prices.get(sel, 0)) if p else 0.0
        buy_rate   = purchase_rates.get(sel)

        ui.info_strip([
            ("보유 수량",   f"{cur_shares:.2f}주"),
            ("매수 평단가", f"${cur_avg:,.2f}"),
            ("현재가",      f"${cur_price:,.2f}"),
            ("현재 환율",   f"₩{rate:,.0f}"),
            *([("매수 환율", f"₩{buy_rate:,.0f}")] if buy_rate else []),
        ])

        c1, c2 = st.columns(2)
        with c1:
            add_shares = st.number_input("추가 매수 수량", min_value=0.01, value=1.0, step=1.0)
        with c2:
            add_price = st.number_input(
                "추가 매수 가격 (USD)", min_value=0.01,
                value=cur_price if cur_price > 0 else 1.0, step=0.01,
            )

        total_shares   = cur_shares + add_shares
        total_cost_usd = cur_shares * cur_avg + add_shares * add_price
        new_avg        = total_cost_usd / total_shares if total_shares else 0
        avg_change     = new_avg - cur_avg
        avg_change_pct = (avg_change / cur_avg * 100) if cur_avg else 0
        pnl_after_pct  = ((cur_price - new_avg) / new_avg * 100) if new_avg else 0
        pnl_after_usd  = (cur_price - new_avg) * total_shares
        recov_pct      = ((new_avg - cur_price) / cur_price * 100) if cur_price else 0

        ui.divider("계산 결과")
        ui.result_grid([
            ("평단가 변화",
             f"{'+'if avg_change>0 else ''}${avg_change:,.2f}",
             f"{'+'if avg_change_pct>0 else ''}{avg_change_pct:.1f}%",
             f"color:{ui.pnl_color(-avg_change)};"),
            ("총 보유 수량",  f"{total_shares:.2f}주",        "", ""),
            ("물탄 후 손익률",
             f"{'+'if pnl_after_pct>=0 else ''}{pnl_after_pct:.2f}%",
             f"{'+'if pnl_after_usd>=0 else ''}${pnl_after_usd:,.2f}",
             f"color:{ui.pnl_color(pnl_after_pct)};"),
            ("원금 회복 필요",
             f"{'+'if recov_pct>=0 else ''}{recov_pct:.2f}%",
             f"현재 ${cur_price:,.2f} → ${new_avg:,.2f}",
             f"color:{ui.pnl_color(-recov_pct)};"),
        ])
        st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
        ui.result_grid(dual_rate_rows("새 평단가",  new_avg,        cur_rate=rate, buy_rate=buy_rate))
        st.markdown("<div style='margin-top:6px;'></div>",  unsafe_allow_html=True)
        ui.result_grid(dual_rate_rows("총 투자금",  total_cost_usd, cur_rate=rate, buy_rate=buy_rate))
