# components/tools/fx_sensitivity.py
import streamlit as st
import ui


_DELTAS = [-15, -10, -5, 0, 5, 10, 15]


def render_fx_sensitivity(portfolio: list[dict], prices: dict[str, float],
                           current_rate: float):
    ui.section_title("환율 감도 분석")

    total_usd = sum(
        prices.get(p["ticker"], p["avg_price_usd"]) * p["shares"]
        for p in portfolio
    )
    if total_usd == 0:
        st.caption("포트폴리오에 종목을 추가하세요.")
        return

    base_krw = total_usd * current_rate
    ui.info_strip([
        ("포트폴리오 USD", f"${total_usd:,.2f}"),
        ("현재 환율",      f"₩{current_rate:,.1f}"),
        ("현재 평가액",    f"₩{base_krw:,.0f}"),
    ])

    with st.container(border=True):
        table = ui.HtmlTable(["환율 변동", "USD/KRW", "평가액", "변화액"], compact=True)
        for delta in _DELTAS:
            r        = current_rate * (1 + delta / 100)
            val_krw  = total_usd * r
            diff_krw = val_krw - base_krw
            is_cur   = delta == 0
            color    = "var(--text-primary)" if is_cur else ui.pnl_color(diff_krw)
            weight   = "font-weight:700;" if is_cur else ""
            bg       = "background:#eff6ff;" if is_cur else ""
            label    = "현재" if is_cur else f"{'+'if delta>0 else ''}{delta}%"
            diff_txt = "—" if is_cur else f"{'+'if diff_krw>=0 else ''}₩{diff_krw:,.0f}"
            css      = f"color:{color};{weight}"
            table.row(
                [(label, css), (f"{r:,.1f}", css),
                 (f"₩{val_krw:,.0f}", css), (diff_txt, css)],
                row_css=bg,
            )
        table.render()
