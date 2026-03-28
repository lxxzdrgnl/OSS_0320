# frontend/components/tx_history.py
"""거래 이력 탭: 실현 손익 + 거래 내역 테이블."""
import streamlit as st
import ui


def _calc_realized_pnl(txns: list) -> float:
    """FIFO 방식으로 실현 손익(USD) 계산."""
    buy_lots: dict[str, list] = {}
    realized = 0.0
    for tx in reversed(txns):
        t = tx["ticker"]
        if tx["type"] == "BUY":
            buy_lots.setdefault(t, []).append([tx["shares"], tx["price_usd"]])
        elif tx["type"] == "SELL" and buy_lots.get(t):
            rem = tx["shares"]
            while rem > 0 and buy_lots[t]:
                bs, bp = buy_lots[t][0]
                used    = min(bs, rem)
                realized += used * (tx["price_usd"] - bp)
                rem -= used
                if used >= bs:
                    buy_lots[t].pop(0)
                else:
                    buy_lots[t][0] = [bs - used, bp]
    return realized


def _render_summary(txns: list, realized_pnl: float) -> None:
    color = ui.pnl_color(realized_pnl)
    sign  = "+" if realized_pnl >= 0 else ""
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f"<div class='fin-card' style='padding:12px 16px;margin-bottom:12px;'>"
            f"<div class='kpi-label'>총 거래 건수</div>"
            f"<div class='kpi-value'>{len(txns)}</div></div>",
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"<div class='fin-card' style='padding:12px 16px;margin-bottom:12px;'>"
            f"<div class='kpi-label'>실현 손익 (추정)</div>"
            f"<div class='kpi-value' style='color:{color};'>"
            f"{sign}${realized_pnl:,.2f}</div></div>",
            unsafe_allow_html=True,
        )


def _render_table(txns: list) -> None:
    table = ui.HtmlTable(
        ["날짜", "종목", "유형", "수량", "단가", "환율", "원화", "메모"],
        compact=True,
    )
    for tx in txns:
        type_color = ui.UP if tx["type"] == "BUY" else ui.DOWN
        fx_str     = f"{tx['exchange_rate']:,.0f}" if tx.get("exchange_rate") else "—"
        krw_str    = (f"₩{tx['shares'] * tx['price_usd'] * tx['exchange_rate']:,.0f}"
                      if tx.get("exchange_rate") else "—")
        table.row([
            tx["created_at"][:10],
            (tx["ticker"],  "font-weight:600;color:var(--text-primary);"),
            (tx["type"],    f"color:{type_color};font-weight:600;"),
            f"{tx['shares']:.2f}주",
            f"${tx['price_usd']:,.2f}",
            (fx_str,  "color:var(--text-muted);"),
            (krw_str, "color:var(--text-muted);"),
            (tx.get("note") or "—", "color:var(--text-muted);font-size:11px;"),
        ])
    table.render()


# ── Public entry point ────────────────────────────────────────────────────────

def render_tx_history(txns: list) -> None:
    if not txns:
        st.markdown(
            "<div class='fin-card' style='text-align:center;padding:48px;margin-top:12px;'>"
            "<span style='color:var(--text-muted);'>거래 기록이 없습니다.</span></div>",
            unsafe_allow_html=True,
        )
        return

    _render_summary(txns, _calc_realized_pnl(txns))
    _render_table(txns)
