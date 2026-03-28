# components/tools/_shared.py
"""도구 탭 공용 계산 헬퍼."""


def dual_rate_rows(label_usd: str, value_usd: float,
                   cur_rate: float, buy_rate: float | None,
                   sub: str = "") -> list[tuple]:
    """
    USD 금액을 현재 환율 / 매수 환율 두 가지로 변환한 result_grid 행 목록 반환.
    buy_rate 가 없으면 현재 환율 기준 1개만 반환.
    """
    cur_krw = value_usd * cur_rate
    rows = [
        (label_usd,       f"${value_usd:,.2f}", sub,            ""),
        ("현재 환율 기준", f"₩{cur_krw:,.0f}",  f"₩{cur_rate:,.0f}", ""),
    ]
    if buy_rate:
        buy_krw  = value_usd * buy_rate
        diff     = buy_krw - cur_krw
        diff_str = f"환율차 {'+'if diff>=0 else ''}₩{diff:,.0f}"
        rows.append(("매수 환율 기준", f"₩{buy_krw:,.0f}", f"₩{buy_rate:,.0f}  {diff_str}", ""))
    return rows
