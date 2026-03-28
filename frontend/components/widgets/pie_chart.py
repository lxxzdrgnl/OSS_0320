# frontend/components/pie_chart.py
import streamlit as st
import plotly.graph_objects as go

_COLORS = [
    "#2563eb", "#16a34a", "#dc2626", "#d97706", "#7c3aed",
    "#0891b2", "#be185d", "#065f46", "#92400e", "#1e40af",
]


def render_holdings_pie(portfolio: list[dict], prices: dict[str, float]):
    """종목별 평가액 비중 파이차트."""
    labels, values = [], []
    for p in portfolio:
        price = prices.get(p["ticker"], p["avg_price_usd"])
        values.append(price * p["shares"])
        labels.append(p["ticker"])

    if not values:
        return

    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(colors=_COLORS[:len(labels)], line=dict(color="#ffffff", width=2)),
        textinfo="label+percent",
        textfont=dict(size=12, color="#374151"),
        hovertemplate="<b>%{label}</b><br>$%{value:,.0f}<br>%{percent}<extra></extra>",
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        margin=dict(l=10, r=10, t=10, b=10),
        height=280,
        annotations=[dict(
            text="보유비중",
            x=0.5, y=0.5,
            font=dict(size=12, color="#9ca3af"),
            showarrow=False,
        )],
    )
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def render_sector_pie(portfolio: list[dict], prices: dict[str, float], sectors: dict[str, str]):
    """섹터별 평가액 비중 파이차트."""
    sector_values: dict[str, float] = {}
    for p in portfolio:
        sector = sectors.get(p["ticker"]) or "기타"
        price = prices.get(p["ticker"], p["avg_price_usd"])
        sector_values[sector] = sector_values.get(sector, 0) + price * p["shares"]

    if not sector_values:
        return

    labels = list(sector_values.keys())
    values = list(sector_values.values())

    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(colors=_COLORS[:len(labels)], line=dict(color="#ffffff", width=2)),
        textinfo="label+percent",
        textfont=dict(size=11, color="#374151"),
        hovertemplate="<b>%{label}</b><br>$%{value:,.0f}<br>%{percent}<extra></extra>",
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        margin=dict(l=10, r=10, t=10, b=10),
        height=280,
        annotations=[dict(
            text="섹터",
            x=0.5, y=0.5,
            font=dict(size=12, color="#9ca3af"),
            showarrow=False,
        )],
    )
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
