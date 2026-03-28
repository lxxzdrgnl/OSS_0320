# frontend/components/tabs/positions.py
"""포지션 관리 탭: 매수/매도 폼 + 보유종목 클릭 테이블."""
import streamlit as st
import api_client

_TABLE_CSS = """
<style>
div.st-key-holds_table {
    border: 1px solid var(--border, #e5e9f0);
    border-radius: 8px;
    overflow: hidden;
}
div.st-key-holds_table div[data-testid="stHorizontalBlock"] {
    gap: 0 !important;
    align-items: stretch !important;
    margin: 0 !important;
}
div.st-key-holds_table div[data-testid="stColumn"] {
    padding: 0 !important;
}
div.st-key-holds_table div[data-testid="stColumn"] > div {
    padding: 0 !important;
    height: 100% !important;
}
/* 버튼 베이스 */
div[class*="st-key-holds_row_"] button {
    background: transparent !important;
    border: none !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    font-size: var(--font-base, 13px) !important;
    font-weight: 400 !important;
    padding: 8px 12px !important;
    min-height: unset !important;
    height: 100% !important;
    width: 100% !important;
    justify-content: flex-start !important;
    transition: background 0.12s ease !important;
}
div[class*="st-key-holds_row_"] button p {
    color: var(--text-secondary, #374151) !important;
    transition: color 0.12s ease !important;
}
/* 행 hover */
div[class*="st-key-holds_row_"]:has(button:hover) button {
    background: var(--bg-row-selected, #dbeafe) !important;
}
div[class*="st-key-holds_row_"]:has(button:hover) button p {
    color: var(--accent-hover, #1d4ed8) !important;
}
/* 행 구분선 */
div[class*="st-key-holds_row_"] {
    border-bottom: 1px solid var(--border, #f3f4f6);
}
div[class*="st-key-holds_row_"]:last-child {
    border-bottom: none;
}
</style>
"""


def _selected_row_css(ticker: str) -> str:
    """선택된 행 스타일 동적 주입."""
    return (
        f"<style>"
        f"div.st-key-holds_row_{ticker} button"
        f"  {{ background: var(--bg-selected, #eff6ff) !important; }}"
        f"div.st-key-holds_row_{ticker} button p"
        f"  {{ color: var(--accent-hover, #1d4ed8) !important; font-weight: 600 !important; }}"
        f"</style>"
    )

_TH = ("font-size:var(--font-xs,11px);color:var(--text-muted);font-weight:600;"
       "padding:7px 12px;text-transform:uppercase;letter-spacing:0.5px;"
       "background:var(--bg-muted);")
_TD = ("font-size:var(--font-base,13px);color:var(--text-secondary);"
       "padding:8px 12px;display:flex;align-items:center;height:100%;")


def _fetch_price() -> None:
    sel = st.session_state.get("pos_select", "")
    if not sel or " — " not in sel:
        return
    try:
        p = api_client.get_stock_price(sel.split(" — ")[0])
        st.session_state["pos_price"] = float(p["price_usd"])
    except Exception:
        st.session_state["pos_price"] = 100.0


def _info_strip(held: float, price: float, rate: float) -> None:
    st.markdown(
        f"<div style='font-size:11px;color:var(--text-muted);margin:4px 0 8px;'>"
        f"보유 {held:.4g}주 &nbsp;·&nbsp; 현재가 ${price:,.2f}"
        f" &nbsp;·&nbsp; ₩{price * rate:,.0f}</div>",
        unsafe_allow_html=True,
    )


def render_positions(portfolio: list, tickers: list, prices: dict, rate: float) -> None:

    # ── ticker options ──────────────────────────────────────────────────────
    try:
        results = api_client.search_stocks("")
        held_set = set(tickers)
        ticker_options = (
            [f"{s['ticker']} — {s['name']}" for s in results if s["ticker"] in held_set] +
            [f"{s['ticker']} — {s['name']}" for s in results if s["ticker"] not in held_set]
        )
    except Exception:
        ticker_options = []

    # ── 보유종목 버튼 클릭 → selectbox 동기화 ──────────────────────────────
    # session_state["pos_ticker"]가 바뀌었으면 selectbox key 초기화
    buy_idx  = 0
    sell_idx = 0

    clicked  = st.session_state.get("pos_ticker")
    synced   = st.session_state.get("_pos_ticker_synced")

    if clicked and clicked != synced and clicked in tickers:
        st.session_state["_pos_ticker_synced"] = clicked
        st.session_state.pop("pos_price", None)
        # pop 대신 직접 값 설정 — 같은 사이클에 pop+재렌더 하면 Streamlit 내부 캐시가 이전 값 복원
        buy_opt = next((o for o in ticker_options if o.startswith(clicked + " — ")), None)
        if buy_opt:
            st.session_state["pos_select"] = buy_opt
        st.session_state["sell_ticker_sel"] = clicked
        buy_idx  = next(
            (i for i, o in enumerate(ticker_options) if o.startswith(clicked + " — ")), 0
        )
        sell_idx = tickers.index(clicked)

    col_forms, col_list = st.columns([1, 2])

    # ══ 왼쪽: 매수/매도 폼 ═══════════════════════════════════════════════════
    with col_forms:
        tab_buy, tab_sell = st.tabs(["매수", "매도"])

        with tab_buy:
            sel_add = st.selectbox(
                "종목", ticker_options if ticker_options else ["검색 불가"],
                key="pos_select", on_change=_fetch_price,
                label_visibility="collapsed", index=buy_idx,
            )
            if "pos_price" not in st.session_state and sel_add and " — " in sel_add:
                _fetch_price()
            buy_tkr  = sel_add.split(" — ")[0] if sel_add and " — " in sel_add else ""
            buy_px   = float(st.session_state.get("pos_price", 100.0))
            buy_held = next((p["shares"] for p in portfolio if p["ticker"] == buy_tkr), 0.0)
            _info_strip(buy_held, buy_px, rate)
            with st.form("pos_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                with c1:
                    pos_shares = st.number_input("수량", min_value=0.01, step=0.01, value=1.0)
                with c2:
                    pos_avg = st.number_input("가격 (USD)", min_value=0.01,
                                              step=0.01, value=buy_px)
                if st.form_submit_button("매수", use_container_width=True):
                    if ticker_options and " — " in sel_add:
                        tkr = sel_add.split(" — ")[0]
                        try:
                            api_client.add_portfolio_item(tkr, pos_shares, pos_avg)
                            api_client.add_transaction(tkr, "BUY", pos_shares, pos_avg,
                                                       rate, "포지션 추가")
                            st.toast(f"{tkr} 매수 완료")
                            st.session_state.pop("pos_price", None)
                            st.session_state.pop("_pos_ticker_synced", None)
                            st.rerun()
                        except Exception as e:
                            st.error(f"실패: {e}")

        with tab_sell:
            if not portfolio:
                st.markdown(
                    "<div style='font-size:12px;color:var(--text-muted);padding:12px 0;'>"
                    "보유 종목이 없습니다.</div>",
                    unsafe_allow_html=True,
                )
            else:
                sell_ticker = st.selectbox(
                    "종목", tickers,
                    key="sell_ticker_sel",
                    label_visibility="collapsed",
                    index=sell_idx,
                )
                held   = float(next((p["shares"] for p in portfolio
                                     if p["ticker"] == sell_ticker), 0.0))
                cur_px = float(prices.get(sell_ticker, 100.0))
                _info_strip(held, cur_px, rate)
                with st.form("sell_form", clear_on_submit=True):
                    c1, c2 = st.columns(2)
                    with c1:
                        sell_shares = st.number_input(
                            "수량", min_value=0.01, max_value=held,
                            step=0.01, value=min(1.0, held),
                        )
                    with c2:
                        sell_price = st.number_input("가격 (USD)", min_value=0.01,
                                                     step=0.01, value=cur_px)
                    if st.form_submit_button("매도", use_container_width=True):
                        try:
                            api_client.sell_portfolio_item(
                                sell_ticker, sell_shares, sell_price, rate, None)
                            st.toast(f"{sell_ticker} {sell_shares:.4g}주 매도 완료")
                            if sell_shares >= held and \
                               st.session_state.get("chart_ticker_val") == sell_ticker:
                                st.session_state.pop("chart_ticker_val", None)
                            st.session_state.pop("_pos_ticker_synced", None)
                            st.rerun()
                        except Exception as e:
                            st.error(f"실패: {e}")

    # ══ 오른쪽: 보유종목 클릭 테이블 ════════════════════════════════════════
    with col_list:
        st.markdown('<p class="sec-title">보유 종목</p>', unsafe_allow_html=True)
        if not portfolio:
            st.markdown(
                "<div class='fin-card' style='text-align:center;padding:32px;'>"
                "<span style='color:var(--text-muted);'>종목이 없습니다.</span></div>",
                unsafe_allow_html=True,
            )
            return

        st.markdown(_TABLE_CSS, unsafe_allow_html=True)

        cur_sel = st.session_state.get("pos_ticker", tickers[0] if tickers else "")
        # 선택된 행 CSS 동적 주입 (primary 버튼 충돌 없이 배경색만 제어)
        if cur_sel:
            st.markdown(_selected_row_css(cur_sel), unsafe_allow_html=True)

        _COLS = [1, 1.1, 1.6, 1.6, 1.2]

        with st.container(key="holds_table"):
            # 헤더
            hcols = st.columns(_COLS)
            for hc, hd in zip(hcols, ["종목", "수량", "평단가", "현재가", "수익률"]):
                hc.markdown(f"<div style='{_TH}'>{hd}</div>", unsafe_allow_html=True)
            st.markdown(
                "<hr style='margin:0;border:none;border-top:2px solid var(--border,#e5e9f0);'>",
                unsafe_allow_html=True,
            )

            # 데이터 행 — 모두 secondary, 선택 표시는 동적 CSS로
            for p in portfolio:
                px   = float(prices.get(p["ticker"], p["avg_price_usd"]))
                avg  = float(p["avg_price_usd"])
                pnlp = ((px - avg) / avg * 100) if avg else 0
                sign = "+" if pnlp >= 0 else ""
                t    = p["ticker"]
                cells = [
                    (f"holds_{t}_0", t),
                    (f"holds_{t}_1", f"{p['shares']:.4g}주"),
                    (f"holds_{t}_2", f"${avg:,.2f}"),
                    (f"holds_{t}_3", f"${px:,.2f}"),
                    (f"holds_{t}_4", f"{sign}{pnlp:.1f}%"),
                ]
                with st.container(key=f"holds_row_{t}"):
                    rc = st.columns(_COLS)
                    for col, (btn_key, label) in zip(rc, cells):
                        with col:
                            if st.button(label, key=btn_key, type="secondary",
                                         use_container_width=True):
                                st.session_state["pos_ticker"] = t
                                st.rerun()
