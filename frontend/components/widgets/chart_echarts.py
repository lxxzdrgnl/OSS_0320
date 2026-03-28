# frontend/components/widgets/chart_echarts.py
"""Apache ECharts candlestick via streamlit components.html (raw CDN)."""
import json
import streamlit as st
import streamlit.components.v1 as components


def render_chart_echarts(
    ticker: str,
    history: list[dict],
    exchange_rate: float,
    avg_price_usd: float | None = None,
    target_price_usd: float | None = None,
    period: str = "1mo",
):
    if not history:
        st.warning(f"{ticker} 차트 데이터가 없습니다.")
        return

    valid = [h for h in history if h.get("close_usd") is not None]
    if not valid:
        st.warning(f"{ticker} 차트 데이터가 없습니다.")
        return

    valid = sorted(valid, key=lambda h: h["date"])

    # ECharts candlestick format: [open, close, low, high]
    dates       = [h["date"] for h in valid]
    candle_data = [
        [h["open_usd"], h["close_usd"], h["low_usd"], h["high_usd"]]
        for h in valid
    ]
    krw_close = [h["close_krw"] for h in valid]

    dates_json     = json.dumps(dates)
    candle_json    = json.dumps(candle_data)
    krw_close_json = json.dumps(krw_close)

    avg_val = float(avg_price_usd) if avg_price_usd is not None else None
    tgt_val = float(target_price_usd) if target_price_usd is not None else None

    avg_series_js = ""
    tgt_series_js = ""

    if avg_val is not None:
        avg_label = f"평균단가 ${avg_val:,.2f}"
        avg_series_js = f"""
        {{
            type: 'line',
            name: '평균단가',
            data: dates.map(() => {avg_val}),
            symbol: 'none',
            silent: true,
            z: 5,
            lineStyle: {{ color: '#2563eb', width: 1.5, type: 'dashed' }},
            emphasis: {{ disabled: true }},
            endLabel: {{
                show: true,
                formatter: '{avg_label}',
                color: '#2563eb',
                fontSize: 11,
                offset: [4, 0],
            }},
        }},"""

    if tgt_val is not None:
        tgt_label = f"목표가 ${tgt_val:,.2f}"
        tgt_series_js = f"""
        {{
            type: 'line',
            name: '목표가',
            data: dates.map(() => {tgt_val}),
            symbol: 'none',
            silent: true,
            z: 5,
            lineStyle: {{ color: '#f97316', width: 1.5, type: 'dotted' }},
            emphasis: {{ disabled: true }},
            endLabel: {{
                show: true,
                formatter: '{tgt_label}',
                color: '#f97316',
                fontSize: 11,
                offset: [4, 0],
            }},
        }},"""

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ background: #ffffff; font-family: Inter, sans-serif; }}
  #chart {{ width: 100%; height: 340px; }}
</style>
</head>
<body>
<div id="chart"></div>
<script src="https://cdn.jsdelivr.net/npm/echarts@5.6.0/dist/echarts.min.js"></script>
<script>
(function () {{
  const dates    = {dates_json};
  const candles  = {candle_json};
  const krwClose = {krw_close_json};

  const chart = echarts.init(document.getElementById('chart'), null, {{
    renderer: 'canvas',
    width:    'auto',
    height:   340,
  }});

  const option = {{
    backgroundColor: '#ffffff',
    animation: false,
    grid: {{
      left:         '2%',
      right:        '68px',
      top:          '8px',
      bottom:       '80px',
      containLabel: false,
    }},
    tooltip: {{
      trigger:     'axis',
      axisPointer: {{ type: 'cross' }},
      backgroundColor: '#1f2937',
      borderColor:     '#374151',
      textStyle: {{
        color:      '#f9fafb',
        fontSize:   12,
        fontFamily: 'Inter, sans-serif',
      }},
      formatter: function (params) {{
        // params[0] is candlestick; data layout: [open, close, low, high]
        const p = params.find(function(x) {{ return x.seriesType === 'candlestick'; }});
        if (!p) return '';
        const idx = p.dataIndex;
        const d   = p.data;   // echarts passes [open, close, low, high]
        const krw = krwClose[idx];
        return (
          '<b>' + p.axisValue + '</b><br/>' +
          'O <b>$' + Number(d[1]).toFixed(2) + '</b>&nbsp;&nbsp;' +
          'H <b>$' + Number(d[4]).toFixed(2) + '</b>&nbsp;&nbsp;' +
          'L <b>$' + Number(d[3]).toFixed(2) + '</b>&nbsp;&nbsp;' +
          'C <b>$' + Number(d[2]).toFixed(2) + '</b><br/>' +
          '₩ <b>' + Math.round(krw).toLocaleString() + '</b>'
        );
      }},
    }},
    xAxis: {{
      type:      'category',
      data:      dates,
      axisLine:  {{ lineStyle: {{ color: '#e5e9f0' }} }},
      axisTick:  {{ show: false }},
      axisLabel: {{ color: '#9ca3af', fontSize: 11, fontFamily: 'Inter, sans-serif' }},
      splitLine: {{ show: false }},
    }},
    yAxis: {{
      scale:     true,
      position:  'right',
      axisLine:  {{ show: false }},
      axisTick:  {{ show: false }},
      splitLine: {{ lineStyle: {{ color: '#f3f4f6' }} }},
      axisLabel: {{
        color:      '#9ca3af',
        fontSize:   11,
        fontFamily: 'Inter, sans-serif',
        formatter:  function (v) {{ return '$' + Number(v).toFixed(2); }},
      }},
    }},
    dataZoom: [
      {{
        type:       'inside',
        xAxisIndex: 0,
        start:      0,
        end:        100,
      }},
      {{
        type:        'slider',
        xAxisIndex:  0,
        start:       0,
        end:         100,
        height:      20,
        bottom:      4,
        borderColor: '#e5e9f0',
        fillerColor: 'rgba(37,99,235,0.08)',
        handleStyle: {{ color: '#2563eb' }},
        textStyle:   {{ color: '#9ca3af', fontSize: 10 }},
      }},
    ],
    series: [
      {{
        type: 'candlestick',
        name: '{ticker}',
        data: candles,
        itemStyle: {{
          color:        '#16a34a',
          color0:       '#dc2626',
          borderColor:  '#16a34a',
          borderColor0: '#dc2626',
        }},
      }},
      {avg_series_js}
      {tgt_series_js}
    ],
  }};

  chart.setOption(option);

  window.addEventListener('resize', function () {{
    chart.resize();
  }});
}})();
</script>
</body>
</html>"""

    components.html(html, height=348, scrolling=False)
