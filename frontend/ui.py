# frontend/ui.py
"""
공유 UI 빌더 — Builder 패턴.

모든 컴포넌트에서 import해서 사용:
    from ui import HtmlTable, info_strip, result_grid, section_title, divider
"""
import streamlit as st

# ── P&L 색상 헬퍼 ─────────────────────────────────────────────────────────────
UP   = "var(--up)"
DOWN = "var(--down)"

def pnl_color(value: float) -> str:
    return UP if value >= 0 else DOWN

def pnl_span(value: float, pct: bool = False) -> str:
    cls  = "up" if value >= 0 else "down"
    sign = "+" if value >= 0 else ""
    return (f"<span class='{cls}'>{sign}{value:.2f}%</span>" if pct
            else f"<span class='{cls}'>{sign}₩{value:,.0f}</span>")


# ── HtmlTable Builder ─────────────────────────────────────────────────────────

_TH = ("padding:9px 14px;font-size:var(--font-xs);color:var(--text-muted);"
       "text-transform:uppercase;letter-spacing:0.6px;font-weight:500;text-align:left;")
_TD = "padding:10px 14px;font-size:var(--font-base);color:var(--text-secondary);"
_TD_COMPACT = "padding:8px 12px;font-size:var(--font-base);color:var(--text-secondary);"


class HtmlTable:
    """
    Builder 패턴 — holdings-table 스타일의 인라인 HTML 테이블을 체이닝으로 구성.

    Usage:
        HtmlTable(["티커", "수량", "수익률"])
            .row(["AAPL", "10주", "+5.2%"])
            .row(["TSLA", "5주",  "-2.1%"], selected=True)
            .render()

    cell 형식:
        - str         →  기본 스타일
        - (str, css)  →  추가 인라인 CSS 적용
    """

    def __init__(self, headers: list[str],
                 css_class: str = "holdings-table",
                 compact: bool = False):
        self._headers   = headers
        self._rows:     list[str] = []
        self._css_class = css_class
        self._td        = _TD_COMPACT if compact else _TD

    def row(self, cells: list, selected: bool = False,
            row_css: str = "") -> "HtmlTable":
        sel_td  = "background-color:var(--bg-row-selected);" if selected else ""
        border  = "border-left:3px solid var(--accent);" if selected else ""
        tds = ""
        for i, cell in enumerate(cells):
            content, extra = cell if isinstance(cell, tuple) else (cell, "")
            tds += f"<td style='{self._td}{sel_td}{extra}{border if i == 0 else ''}'>{content}</td>"
        self._rows.append(f"<tr style='{row_css}'>{tds}</tr>")
        return self

    def render(self) -> None:
        ths = "".join(f"<th style='{_TH}'>{h}</th>" for h in self._headers)
        trs = "".join(self._rows)
        st.markdown(
            f"<table class='{self._css_class}'>"
            f"<thead><tr>{ths}</tr></thead>"
            f"<tbody>{trs}</tbody></table>",
            unsafe_allow_html=True,
        )


# ── 공유 UI 헬퍼 ──────────────────────────────────────────────────────────────

def section_title(text: str) -> None:
    """도구 탭 섹션 제목."""
    st.markdown(f"<p class='sec-title'>{text}</p>", unsafe_allow_html=True)


def info_strip(items: list[tuple[str, str]]) -> None:
    """라벨+값 칩 행 — 읽기 전용 자동 로딩 정보."""
    chips = "".join(
        f"<div style='display:flex;flex-direction:column;gap:3px;'>"
        f"<span style='font-size:var(--font-xs);color:var(--text-muted);text-transform:uppercase;"
        f"letter-spacing:0.6px;font-weight:500;'>{lbl}</span>"
        f"<span style='font-size:var(--font-base);font-weight:600;"
        f"color:var(--text-primary);'>{val}</span></div>"
        for lbl, val in items
    )
    st.markdown(
        f"<div style='display:flex;gap:22px;flex-wrap:wrap;padding:12px 16px;"
        f"background:var(--bg-muted);border-radius:var(--radius-md);"
        f"border:1px solid var(--border);margin-bottom:14px;'>{chips}</div>",
        unsafe_allow_html=True,
    )


def result_grid(items: list[tuple[str, str, str, str]]) -> None:
    """결과 카드 그리드. items = [(label, value, sub, color_css), ...]"""
    cards = "".join(
        f"<div style='flex:1;min-width:130px;padding:14px 16px;"
        f"background:var(--bg-muted);border:1px solid var(--border);"
        f"border-radius:var(--radius-md);'>"
        f"<div style='font-size:var(--font-xs);color:var(--text-muted);text-transform:uppercase;"
        f"letter-spacing:0.6px;margin-bottom:6px;font-weight:500;'>{lbl}</div>"
        f"<div style='font-size:var(--font-xl);font-weight:700;line-height:1.2;{color}'>{val}</div>"
        f"{'<div style=font-size:var(--font-xs);color:var(--text-muted);margin-top:4px;>' + sub + '</div>' if sub else ''}"
        f"</div>"
        for lbl, val, sub, color in items
    )
    st.markdown(
        f"<div style='display:flex;gap:10px;flex-wrap:wrap;'>{cards}</div>",
        unsafe_allow_html=True,
    )


def divider(label: str = "") -> None:
    inner = (
        f"<span style='font-size:var(--font-xs);color:var(--text-muted);text-transform:uppercase;"
        f"letter-spacing:0.6px;font-weight:500;'>{label}</span>"
        if label else ""
    )
    st.markdown(
        f"<div style='border-top:1px solid var(--border);margin:14px 0 10px 0;"
        f"display:flex;align-items:center;gap:8px;'>{inner}</div>",
        unsafe_allow_html=True,
    )
