# frontend/components/chart.py
import streamlit as st
import plotly.graph_objects as go


def render_chart(ticker: str, history: list[dict], exchange_rate: float):
    if not history:
        st.warning(f"{ticker} 차트 데이터가 없습니다.")
        return

    dates      = [h["date"] for h in history]
    prices_usd = [h["close_usd"] for h in history]
    prices_krw = [h["close_krw"] for h in history]

    fig = go.Figure()

    # Left Y-axis: USD price
    fig.add_trace(go.Scatter(
        x=dates,
        y=prices_usd,
        name=f"{ticker} (USD)",
        line=dict(color="#90cdf4", width=2.5),
        yaxis="y1",
        hovertemplate="<b>%{x}</b><br>USD: $%{y:,.2f}<extra></extra>",
        fill="tozeroy",
        fillcolor="rgba(144, 205, 244, 0.06)",
    ))

    # Right Y-axis: KRW price
    fig.add_trace(go.Scatter(
        x=dates,
        y=prices_krw,
        name=f"{ticker} (KRW)",
        line=dict(color="#68d391", width=2, dash="dot"),
        yaxis="y2",
        hovertemplate="<b>%{x}</b><br>KRW: ₩%{y:,.0f}<extra></extra>",
    ))

    fig.update_layout(
        title=dict(
            text=f"<b>{ticker}</b> 주가 추이  ·  환율 {exchange_rate:,.1f} 원/USD",
            font=dict(color="rgba(255,255,255,0.85)", size=15),
            x=0,
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.03)",
        font=dict(color="rgba(255,255,255,0.65)", family="sans-serif"),
        legend=dict(
            bgcolor="rgba(0,0,0,0.35)",
            bordercolor="rgba(255,255,255,0.1)",
            borderwidth=1,
            font=dict(color="rgba(255,255,255,0.75)"),
        ),
        xaxis=dict(
            gridcolor="rgba(255,255,255,0.06)",
            showgrid=True,
            zeroline=False,
            tickfont=dict(color="rgba(255,255,255,0.5)"),
        ),
        yaxis=dict(
            title="Price (USD)",
            gridcolor="rgba(255,255,255,0.06)",
            tickprefix="$",
            titlefont=dict(color="#90cdf4"),
            tickfont=dict(color="#90cdf4"),
            zeroline=False,
        ),
        yaxis2=dict(
            title="Price (KRW)",
            overlaying="y",
            side="right",
            tickprefix="₩",
            titlefont=dict(color="#68d391"),
            tickfont=dict(color="#68d391"),
            showgrid=False,
            zeroline=False,
        ),
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor="rgba(13,17,23,0.9)",
            bordercolor="rgba(255,255,255,0.15)",
            font=dict(color="white"),
        ),
        height=420,
        margin=dict(l=10, r=10, t=50, b=10),
    )

    st.plotly_chart(fig, use_container_width=True)
