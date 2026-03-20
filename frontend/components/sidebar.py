# frontend/components/sidebar.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import api_client


def render_sidebar():
    with st.sidebar:
        st.markdown("## 🌌 Portfolio")
        st.markdown("---")

        # Exchange rate widget
        try:
            fx = api_client.get_exchange_rate()
            cached_label = "캐시" if fx.get("cached") else "실시간"
            st.markdown(f"""
            <div class="glass-card" style="padding:12px 16px; margin-bottom:16px; border-radius:12px;">
                <div style="font-size:10px; color:rgba(255,255,255,0.4); text-transform:uppercase; letter-spacing:1px;">
                    💱 USD / KRW &nbsp;·&nbsp; {cached_label}
                </div>
                <div style="font-size:26px; font-weight:700; color:#f6e05e; margin-top:4px;">
                    {fx['rate']:,.1f}
                </div>
            </div>""", unsafe_allow_html=True)
        except Exception:
            st.warning("환율 로드 실패")

        # Add stock form
        with st.expander("➕ 종목 추가", expanded=False):
            try:
                results = api_client.search_stocks("")
                ticker_options = [f"{s['ticker']} — {s['name']}" for s in results]
            except Exception:
                ticker_options = []

            with st.form("add_stock_form", clear_on_submit=True):
                selected = st.selectbox(
                    "종목 선택 (S&P 500)",
                    ticker_options if ticker_options else ["검색 불가"],
                    key="stock_select",
                )
                shares = st.number_input("보유 수량", min_value=0.01, step=0.01, value=1.0)
                avg_price = st.number_input("매수 평단가 (USD)", min_value=0.01, step=0.01, value=100.0)
                submitted = st.form_submit_button("추가", use_container_width=True)

                if submitted and ticker_options:
                    ticker = selected.split(" — ")[0]
                    try:
                        api_client.add_portfolio_item(ticker, shares, avg_price)
                        st.success(f"✅ {ticker} 추가 완료!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"추가 실패: {e}")

        st.markdown("---")
        st.markdown("**📋 내 종목**")

        # Portfolio list
        try:
            portfolio = api_client.get_portfolio()
            if not portfolio:
                st.caption("종목을 추가해주세요.")
            else:
                for item in portfolio:
                    col_info, col_del = st.columns([4, 1])
                    with col_info:
                        st.markdown(
                            f"<div style='font-size:13px;font-weight:600;color:white;'>{item['ticker']}</div>"
                            f"<div style='font-size:10px;color:rgba(255,255,255,0.4);'>"
                            f"{item['shares']}주 @ ${item['avg_price_usd']:,.2f}</div>",
                            unsafe_allow_html=True,
                        )
                    with col_del:
                        if st.button("🗑", key=f"del_{item['ticker']}", help=f"{item['ticker']} 삭제"):
                            try:
                                api_client.delete_portfolio_item(item["ticker"])
                                st.rerun()
                            except Exception as e:
                                st.error(f"삭제 실패: {e}")
        except Exception as e:
            st.error(f"목록 로드 실패: {e}")
