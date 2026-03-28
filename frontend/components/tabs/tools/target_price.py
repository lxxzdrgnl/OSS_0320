# components/tools/target_price.py
import streamlit as st
import ui


def render_target_price(portfolio: list[dict], prices: dict[str, float]):
    ui.section_title("목표가 설정")
    if not portfolio:
        st.caption("포트폴리오에 종목을 추가하세요.")
        return

    tickers = [p["ticker"] for p in portfolio]
    st.session_state.setdefault("tp_ticker", tickers[0])
    targets: dict = st.session_state.setdefault("target_prices", {})

    with st.container(border=True):
        sel       = st.selectbox("종목", tickers, key="tp_ticker", label_visibility="collapsed")
        cur_price = prices.get(sel, 0)
        cur_tgt   = float(targets.get(sel, round(cur_price * 1.10, 2)))

        ui.info_strip([
            ("현재가",     f"${cur_price:,.2f}"),
            ("현재 목표가", f"${cur_tgt:,.2f}" if sel in targets else "미설정"),
        ])

        c1, c2 = st.columns([3, 1])
        with c1:
            new_tgt = st.number_input("목표가 (USD)", min_value=0.01,
                                      value=cur_tgt, step=1.0, key="tp_val")
        with c2:
            st.write("")
            if st.button("저장", key="tp_set", use_container_width=True):
                targets[sel] = new_tgt
                st.toast("저장됨")

        if not targets:
            return

        ui.divider("목표가 현황")
        for t in list(targets.keys()):
            tgt   = targets[t]
            cp    = prices.get(t, 0)
            pct   = ((cp - tgt) / tgt * 100) if tgt else 0
            done  = cp >= tgt
            pbar  = min(100, max(0, (cp / tgt * 100))) if tgt else 0
            color = ui.UP if done else ui.DOWN
            status = "달성 ✓" if done else f"{pct:+.1f}%"

            col_t, col_cp, col_tg, col_pb, col_st, col_del = st.columns([1, 1, 1, 1.2, 0.9, 0.4])
            with col_t:
                st.markdown(f"<span style='font-weight:600;font-size:var(--font-base);'>{t}</span>",
                            unsafe_allow_html=True)
            with col_cp:
                st.markdown(f"<span style='font-size:var(--font-base);'>${cp:,.2f}</span>",
                            unsafe_allow_html=True)
            with col_tg:
                st.markdown(f"<span style='font-size:var(--font-base);'>${tgt:,.2f}</span>",
                            unsafe_allow_html=True)
            with col_pb:
                bar_color = ui.UP if done else "var(--accent)"
                st.markdown(
                    f"<div style='background:var(--border);border-radius:var(--radius-sm);height:6px;"
                    f"width:80px;overflow:hidden;margin-top:6px;'>"
                    f"<div style='background:{bar_color};height:100%;width:{pbar:.0f}%;'>"
                    f"</div></div>",
                    unsafe_allow_html=True,
                )
            with col_st:
                st.markdown(
                    f"<span style='color:{color};font-weight:600;"
                    f"font-size:var(--font-base);'>{status}</span>",
                    unsafe_allow_html=True,
                )
            with col_del:
                if st.button("✕", key=f"del_tp_{t}", use_container_width=True):
                    del targets[t]
                    st.rerun()
