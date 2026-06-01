import duckdb
import pandas as pd
import json
from pathlib import Path
from datetime import datetime

sql = r'''WITH tickers AS (
    SELECT * FROM read_csv_auto('./Datasets/SHARADAR-TICKERS.csv')
), prices_raw AS (
    SELECT * FROM read_csv_auto('./Datasets/prices-2012-2018.csv')
), fs_tickers AS (
    SELECT DISTINCT ticker
    FROM tickers
    WHERE sector = 'Financial Services' AND ticker IS NOT NULL
), valid_tickers AS (
    SELECT column_name AS ticker
    FROM (DESCRIBE prices_raw)
    WHERE column_name <> 'date' AND column_name IN (SELECT ticker FROM fs_tickers)
), daily_prices AS (
    SELECT CAST(date AS DATE) AS date, ticker, price
    FROM prices_raw
    UNPIVOT(price FOR ticker IN (SELECT ticker FROM valid_tickers)) AS u
    WHERE CAST(date AS DATE) >= DATE '2018-01-01'
      AND CAST(date AS DATE) < DATE '2019-01-01'
      AND price IS NOT NULL
      AND ticker IN (SELECT ticker FROM fs_tickers)
), monthly_returns AS (
    WITH monthly_last AS (
        SELECT ticker, date_trunc('month', date) AS month_start, price,
               row_number() OVER (PARTITION BY ticker, date_trunc('month', date) ORDER BY date DESC) AS rn
        FROM daily_prices
    ), monthly_close AS (
        SELECT ticker, month_start, price AS month_end_price
        FROM monthly_last
        WHERE rn = 1
    )
    SELECT ticker, CAST(month_start AS DATE) AS month,
           ((month_end_price / lag(month_end_price) OVER (PARTITION BY ticker ORDER BY month_start)) - 1) * 100 AS monthly_return_pct
    FROM monthly_close
)
SELECT 'tab1_daily_prices' AS tab_name, CAST(date AS VARCHAR) AS period, ticker, price, CAST(NULL AS DOUBLE) AS monthly_return_pct
FROM daily_prices
UNION ALL
SELECT 'tab2_monthly_returns' AS tab_name, CAST(month AS VARCHAR) AS period, ticker, CAST(NULL AS DOUBLE) AS price, monthly_return_pct
FROM monthly_returns
ORDER BY tab_name, ticker, period'''

con = duckdb.connect()
con.execute("CREATE OR REPLACE VIEW prices_raw AS SELECT * FROM read_csv_auto('./Datasets/prices-2012-2018.csv')")
df = con.execute(sql).fetch_df()

daily_df = df[df['tab_name'] == 'tab1_daily_prices'].copy()
monthly_df = df[df['tab_name'] == 'tab2_monthly_returns'].copy()

daily_df['period'] = pd.to_datetime(daily_df['period'])
monthly_df['period'] = monthly_df['period'].astype(str)

price_min = float(daily_df['price'].min()) if not daily_df.empty else None
price_max = float(daily_df['price'].max()) if not daily_df.empty else None
ticker_count = int(daily_df['ticker'].nunique()) if not daily_df.empty else 0
daily_rows = int(len(daily_df))
monthly_rows = int(len(monthly_df))
latest_day = daily_df['period'].max().strftime('%Y-%m-%d') if not daily_df.empty else ''
first_day = daily_df['period'].min().strftime('%Y-%m-%d') if not daily_df.empty else ''

monthly_non_null = monthly_df.dropna(subset=['monthly_return_pct']).copy()
best_row = monthly_non_null.loc[monthly_non_null['monthly_return_pct'].idxmax()] if not monthly_non_null.empty else None
worst_row = monthly_non_null.loc[monthly_non_null['monthly_return_pct'].idxmin()] if not monthly_non_null.empty else None
avg_daily = daily_df.groupby('period', as_index=False)['price'].mean().sort_values('period')
avg_monthly = monthly_non_null.groupby('period', as_index=False)['monthly_return_pct'].mean().sort_values('period')
summary_monthly = monthly_non_null.groupby('ticker', as_index=False).agg(avg_monthly_return=('monthly_return_pct', 'mean'), best_month=('monthly_return_pct', 'max'), worst_month=('monthly_return_pct', 'min')).sort_values('avg_monthly_return', ascending=False)

def to_js_points_date(df_, xcol, ycol):
    return [{'x': pd.to_datetime(x).strftime('%Y-%m-%d'), 'y': None if pd.isna(y) else round(float(y), 4)} for x, y in zip(df_[xcol], df_[ycol])]

def to_js_points_cat(df_, xcol, ycol):
    return [{'x': str(x), 'y': None if pd.isna(y) else round(float(y), 4)} for x, y in zip(df_[xcol], df_[ycol])]

summary_rows = ''.join(
    f"<tr><td>{r.ticker}</td><td class='{'pos' if r.avg_monthly_return >= 0 else 'neg'}'>{r.avg_monthly_return:.2f}%</td><td class='pos'>{r.best_month:.2f}%</td><td class='neg'>{r.worst_month:.2f}%</td></tr>"
    for r in summary_monthly.itertuples(index=False)
)
daily_rows_html = ''.join(
    f"<tr><td>{d.period.strftime('%Y-%m-%d')}</td><td>{d.ticker}</td><td>{d.price:.6f}</td></tr>"
    for d in daily_df.sort_values(['ticker', 'period']).itertuples(index=False)
)
monthly_rows_html = ''.join(
    f"<tr><td>{m.period}</td><td>{m.ticker}</td><td class='{'pos' if (pd.notna(m.monthly_return_pct) and m.monthly_return_pct >= 0) else 'neg' if pd.notna(m.monthly_return_pct) else ''}'>{'' if pd.isna(m.monthly_return_pct) else f'{m.monthly_return_pct:.6f}'}</td></tr>"
    for m in monthly_df.sort_values(['ticker', 'period']).itertuples(index=False)
)

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Financial Services Prices & Monthly Returns - 2018</title>
<style>
body {{ font-family: Arial, Helvetica, sans-serif; margin: 0; background: #f4f7fb; color: #1f2937; }}
.container {{ max-width: 1440px; margin: 0 auto; padding: 24px; }}
.header {{ background: linear-gradient(135deg, #0f172a, #1d4ed8); color: white; padding: 24px; border-radius: 16px; box-shadow: 0 10px 30px rgba(0,0,0,.15); }}
.header h1 {{ margin: 0 0 8px 0; font-size: 30px; }}
.header p {{ margin: 0; opacity: .92; }}
.kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; margin: 20px 0; }}
.card,.chart-card,.table-wrap {{ background: white; border-radius: 14px; box-shadow: 0 4px 18px rgba(15,23,42,.08); }}
.card {{ padding: 18px; }} .chart-card {{ padding: 18px; }} .table-wrap {{ padding: 12px; overflow: auto; }}
.card .label {{ font-size: 12px; text-transform: uppercase; letter-spacing: .08em; color: #64748b; margin-bottom: 8px; }}
.card .value {{ font-size: 28px; font-weight: 700; }}
.card .sub {{ margin-top: 6px; color: #64748b; font-size: 13px; }}
.grid2 {{ display: grid; grid-template-columns: 1.4fr 1fr; gap: 16px; margin-bottom: 20px; }}
.chart-title {{ font-size: 16px; font-weight: 700; margin-bottom: 10px; }}
.tabs {{ display: flex; gap: 10px; margin: 16px 0; flex-wrap: wrap; }}
.tab-btn {{ border: none; background: #dbeafe; color: #1d4ed8; padding: 10px 16px; border-radius: 999px; cursor: pointer; font-weight: 700; }}
.tab-btn.active {{ background: #1d4ed8; color: white; }}
.tab-panel {{ display: none; }} .tab-panel.active {{ display: block; }}
.controls {{ display: flex; gap: 12px; flex-wrap: wrap; align-items: center; margin-bottom: 12px; }}
input, select {{ padding: 10px 12px; border: 1px solid #cbd5e1; border-radius: 10px; background: white; }}
table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
thead th {{ position: sticky; top: 0; background: #eff6ff; color: #0f172a; z-index: 1; cursor:pointer; }}
th, td {{ padding: 10px 12px; border-bottom: 1px solid #e2e8f0; text-align: left; white-space: nowrap; }}
tbody tr:hover {{ background: #f8fafc; }}
.small {{ font-size: 12px; color: #64748b; }} .badge {{ display: inline-block; padding: 4px 8px; border-radius: 999px; background: #e2e8f0; font-size: 12px; font-weight: 700; }}
.pos {{ color: #15803d; font-weight: 700; }} .neg {{ color: #b91c1c; font-weight: 700; }} .footer {{ margin-top: 14px; color: #64748b; font-size: 12px; }} canvas {{ width: 100%; height: 320px; }}
@media (max-width: 1024px) {{ .grid2 {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<div class="container">
<div class="header">
<h1>Financial Services Stocks in 2018</h1>
<p>Interactive daily prices and monthly returns for tickers in <strong>Financial Services</strong>, matched between <strong>SHARADAR-TICKERS.csv</strong> and <strong>prices-2012-2018.csv</strong>.</p>
</div>
<div class="kpis">
<div class="card"><div class="label">Matched Tickers</div><div class="value">{ticker_count}</div><div class="sub">Present in both files</div></div>
<div class="card"><div class="label">Daily Price Rows</div><div class="value">{daily_rows:,}</div><div class="sub">{first_day} to {latest_day}</div></div>
<div class="card"><div class="label">Monthly Return Rows</div><div class="value">{monthly_rows:,}</div><div class="sub">Month-end pct_change × 100</div></div>
<div class="card"><div class="label">Price Range</div><div class="value">{'' if price_min is None else f'${price_min:,.2f} - ${price_max:,.2f}'}</div><div class="sub">Across all filtered daily prices</div></div>
</div>
<div class="grid2">
<div class="chart-card"><div class="chart-title">Average Daily Price Across Matched Tickers</div><canvas id="dailyChart"></canvas></div>
<div class="chart-card"><div class="chart-title">Average Monthly Return Across Matched Tickers</div><canvas id="monthlyChart"></canvas><div class="small" style="margin-top:10px;">Best monthly move: {'' if best_row is None else f"<span class='pos'>{best_row['ticker']} {best_row['period']}: {best_row['monthly_return_pct']:.2f}%</span>"}<br>Worst monthly move: {'' if worst_row is None else f"<span class='neg'>{worst_row['ticker']} {worst_row['period']}: {worst_row['monthly_return_pct']:.2f}%</span>"}</div></div>
</div>
<div class="chart-card" style="margin-bottom:20px;"><div class="chart-title">Top Tickers by Average Monthly Return</div><div class="table-wrap" style="max-height:320px;"><table><thead><tr><th>Ticker</th><th>Avg Monthly Return %</th><th>Best Month %</th><th>Worst Month %</th></tr></thead><tbody>{summary_rows}</tbody></table></div></div>
<div class="tabs"><button class="tab-btn active" data-tab="daily">Tab 1: Daily Prices</button><button class="tab-btn" data-tab="monthly">Tab 2: Monthly Returns</button></div>
<div id="daily" class="tab-panel active"><div class="controls"><input type="text" id="dailySearch" placeholder="Search ticker or date..."><select id="dailyTickerFilter"><option value="">All tickers</option></select><span class="badge">Rows: {daily_rows:,}</span></div><div class="table-wrap" style="max-height:700px;"><table id="dailyTable"><thead><tr><th>Date</th><th>Ticker</th><th>Price</th></tr></thead><tbody>{daily_rows_html}</tbody></table></div></div>
<div id="monthly" class="tab-panel"><div class="controls"><input type="text" id="monthlySearch" placeholder="Search ticker or month..."><select id="monthlyTickerFilter"><option value="">All tickers</option></select><span class="badge">Rows: {monthly_rows:,}</span></div><div class="table-wrap" style="max-height:700px;"><table id="monthlyTable"><thead><tr><th>Month</th><th>Ticker</th><th>Monthly Return %</th></tr></thead><tbody>{monthly_rows_html}</tbody></table></div></div>
<div class="footer">All rows returned by the DuckDB query are included. Search, filter, sort, and tab navigation are available client-side.</div>
</div>
<script>
const dailySeriesData = {json.dumps(to_js_points_date(avg_daily, 'period', 'price'))};
const monthlySeriesData = {json.dumps(to_js_points_cat(avg_monthly, 'period', 'monthly_return_pct'))};
function drawLineChart(canvasId, points, color, yFmt, zeroLine=false) {{ const canvas=document.getElementById(canvasId); const dpr=window.devicePixelRatio||1; const rect=canvas.getBoundingClientRect(); canvas.width=rect.width*dpr; canvas.height=rect.height*dpr; const ctx=canvas.getContext('2d'); ctx.scale(dpr,dpr); const w=rect.width,h=rect.height,m={{top:20,right:20,bottom:40,left:56}}; ctx.clearRect(0,0,w,h); const vals=points.map(p=>p.y).filter(v=>v!==null&&!isNaN(v)); if(!vals.length) return; let min=Math.min(...vals),max=Math.max(...vals); if(min===max){{min-=1;max+=1;}} const xStep=points.length>1?(w-m.left-m.right)/(points.length-1):0; const y=v=>m.top+(max-v)*(h-m.top-m.bottom)/(max-min); const x=i=>m.left+i*xStep; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1; for(let i=0;i<5;i++){{ const val=min+(max-min)*i/4; const yy=y(val); ctx.beginPath(); ctx.moveTo(m.left,yy); ctx.lineTo(w-m.right,yy); ctx.stroke(); ctx.fillStyle='#64748b'; ctx.font='12px Arial'; ctx.fillText(yFmt(val),6,yy+4); }} if(zeroLine&&min<0&&max>0){{ const zy=y(0); ctx.strokeStyle='#94a3b8'; ctx.setLineDash([5,5]); ctx.beginPath(); ctx.moveTo(m.left,zy); ctx.lineTo(w-m.right,zy); ctx.stroke(); ctx.setLineDash([]); }} ctx.strokeStyle=color; ctx.lineWidth=2.2; ctx.beginPath(); points.forEach((p,i)=>{{ if(p.y===null||isNaN(p.y)) return; const xx=x(i),yy=y(p.y); if(i===0) ctx.moveTo(xx,yy); else ctx.lineTo(xx,yy); }}); ctx.stroke(); ctx.fillStyle=color; points.forEach((p,i)=>{{ if(p.y===null||isNaN(p.y)) return; const xx=x(i),yy=y(p.y); ctx.beginPath(); ctx.arc(xx,yy,2.5,0,Math.PI*2); ctx.fill(); }}); ctx.fillStyle='#64748b'; ctx.font='11px Arial'; const tickCount=Math.min(6,points.length); for(let i=0;i<tickCount;i++){{ const idx=Math.round(i*(points.length-1)/Math.max(tickCount-1,1)); const label=points[idx].x; ctx.save(); ctx.translate(x(idx), h-8); ctx.rotate(-0.45); ctx.fillText(label, 0, 0); ctx.restore(); }} }}
function populateTickerFilters() {{ const tickers=Array.from(new Set(Array.from(document.querySelectorAll('#dailyTable tbody tr td:nth-child(2)')).map(td=>td.textContent))).sort(); ['dailyTickerFilter','monthlyTickerFilter'].forEach(id=>{{ const sel=document.getElementById(id); tickers.forEach(t=>{{ const o=document.createElement('option'); o.value=t; o.textContent=t; sel.appendChild(o); }}); }}); }}
function filterTable(tableId, searchId, filterId) {{ const q=document.getElementById(searchId).value.toLowerCase(); const ticker=document.getElementById(filterId).value; document.querySelectorAll(`#${{tableId}} tbody tr`).forEach(tr=>{{ const text=tr.textContent.toLowerCase(); const t=tr.children[1].textContent; tr.style.display=(text.includes(q)&&(!ticker||t===ticker))?'':'none'; }}); }}
function enableSort(tableId) {{ const table=document.getElementById(tableId); table.querySelectorAll('thead th').forEach((th,idx)=>{{ let asc=true; th.addEventListener('click',()=>{{ const rows=Array.from(table.querySelectorAll('tbody tr')); rows.sort((a,b)=>{{ const av=a.children[idx].textContent.trim(); const bv=b.children[idx].textContent.trim(); const an=parseFloat(av), bn=parseFloat(bv); let cmp; if(!isNaN(an)&&!isNaN(bn)) cmp=an-bn; else cmp=av.localeCompare(bv); return asc?cmp:-cmp; }}); asc=!asc; const tbody=table.querySelector('tbody'); rows.forEach(r=>tbody.appendChild(r)); }}); }}); }}
document.querySelectorAll('.tab-btn').forEach(btn=>btn.addEventListener('click',()=>{{ document.querySelectorAll('.tab-btn').forEach(b=>b.classList.remove('active')); document.querySelectorAll('.tab-panel').forEach(p=>p.classList.remove('active')); btn.classList.add('active'); document.getElementById(btn.dataset.tab).classList.add('active'); }}));
['dailySearch','dailyTickerFilter'].forEach(id=>document.getElementById(id).addEventListener('input',()=>filterTable('dailyTable','dailySearch','dailyTickerFilter')));
['monthlySearch','monthlyTickerFilter'].forEach(id=>document.getElementById(id).addEventListener('input',()=>filterTable('monthlyTable','monthlySearch','monthlyTickerFilter')));
populateTickerFilters(); enableSort('dailyTable'); enableSort('monthlyTable'); drawLineChart('dailyChart', dailySeriesData, '#2563eb', v => '$' + v.toFixed(2)); drawLineChart('monthlyChart', monthlySeriesData, '#16a34a', v => v.toFixed(2) + '%', true); window.addEventListener('resize',()=>{{ drawLineChart('dailyChart', dailySeriesData, '#2563eb', v => '$' + v.toFixed(2)); drawLineChart('monthlyChart', monthlySeriesData, '#16a34a', v => v.toFixed(2) + '%', true); }});
</script>
</body>
</html>'''

out = Path('./output')
out.mkdir(exist_ok=True)
filename = out / f"financial_services_2018_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
filename.write_text(html, encoding='utf-8')
print(json.dumps({
    'html_path': './' + filename.as_posix().lstrip('./'),
    'row_count': int(len(df)),
    'daily_rows': daily_rows,
    'monthly_rows': monthly_rows,
    'exists': filename.exists()
}))