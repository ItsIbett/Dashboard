import pandas as pd
import plotly.graph_objs as go
import plotly.io as pio
from datetime import datetime
from pathlib import Path

# Path ke data Anda
DATA_PATH = r"D:\Semester 5\Visualisasi dan Interpertasi Data\UTS\tokopedia.xlsx"
OUT_HTML = "index.html"

# Membaca data dari file Excel
file_path = 'tokopedia.xlsx'  # Ganti dengan path file Anda
df_data = pd.read_excel(file_path, sheet_name='df')

# Pastikan kolom yang diperlukan ada dan data dalam format yang tepat
df_data['order_date'] = pd.to_datetime(df_data['order_date'])  # Convert ke format datetime
df_data['net_profit'] = df_data['after_discount'] - df_data['cogs']  # Hitung net profit

# Agregasi data berdasarkan kategori untuk mendapatkan total sales, net profit, dan AOV
category_aggregated = df_data.groupby('category').agg(
    sales_value=('after_discount', 'sum'),
    net_profit=('net_profit', 'sum'),
    num_orders=('qty_ordered', 'sum')
).reset_index()

category_aggregated['AOV'] = category_aggregated['sales_value'] / category_aggregated['num_orders']

# Grafik perbandingan kategori
category_figure = {
    'data': [
        go.Bar(x=category_aggregated['category'], y=category_aggregated['sales_value'], name='Sales Value', marker=dict(color='#1f77b4')),
        go.Bar(x=category_aggregated['category'], y=category_aggregated['net_profit'], name='Net Profit', marker=dict(color='#ff7f0e')),
        go.Bar(x=category_aggregated['category'], y=category_aggregated['AOV'], name='AOV', marker=dict(color='#2ca02c')),
    ],
    'layout': go.Layout(
        title='Sales, Net Profit, and AOV by Category',
        barmode='group',
        xaxis={'title': 'Category'},
        yaxis={'title': 'Value (in currency)'},
        template='plotly_dark',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='#1a1a1a',
    )
}

# Data untuk grafik time series
df_data_monthly = df_data.groupby(df_data['order_date'].dt.to_period('M')).agg(
    sales_value=('after_discount', 'sum'),
    net_profit=('net_profit', 'sum'),
    num_orders=('qty_ordered', 'sum')
).reset_index()

df_data_monthly['AOV'] = df_data_monthly['sales_value'] / df_data_monthly['num_orders']

# Grafik time series
time_series_figure = {
    'data': [
        go.Scatter(x=df_data_monthly['order_date'].astype(str), y=df_data_monthly['sales_value'], mode='lines', name='Sales Value', line=dict(color='#1f77b4', width=3)),
        go.Scatter(x=df_data_monthly['order_date'].astype(str), y=df_data_monthly['net_profit'], mode='lines', name='Net Profit', line=dict(color='#ff7f0e', width=3)),
        go.Scatter(x=df_data_monthly['order_date'].astype(str), y=df_data_monthly['AOV'], mode='lines', name='AOV', line=dict(color='#2ca02c', width=3), yaxis='y2'),
    ],
    'layout': go.Layout(
        title='Monthly Sales, Net Profit, and AOV',
        xaxis={'title': 'Date'},
        yaxis={'title': 'Sales & Net Profit (in currency)'},
        yaxis2={'title': 'AOV', 'overlaying': 'y', 'side': 'right'},
        template='plotly_dark',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='#1a1a1a',
    )
}

# Grafik Pie untuk distribusi sales
pie_chart_figure = {
    'data': [
        go.Pie(
            labels=category_aggregated['category'],
            values=category_aggregated['sales_value'],
            name='Sales Distribution by Category',
            hole=0.3,
            marker=dict(colors=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'])
        )
    ],
    'layout': go.Layout(
        title='Sales Distribution by Category',
        template='plotly_dark',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='#1a1a1a',
    )
}

# Grafik Line untuk hubungan antara Net Profit dan Sales Value
line_figure = {
    'data': [
        go.Scatter(
            x=category_aggregated['category'],
            y=category_aggregated['sales_value'],
            mode='lines+markers',
            name='Sales Value',
            line=dict(color='#1f77b4', width=3)
        ),
        go.Scatter(
            x=category_aggregated['category'],
            y=category_aggregated['net_profit'],
            mode='lines+markers',
            name='Net Profit',
            line=dict(color='#ff7f0e', width=3)
        ),
    ],
    'layout': go.Layout(
        title='Net Profit vs Sales Value (Line Chart)',
        xaxis={'title': 'Category'},
        yaxis={'title': 'Value (in currency)'},
        template='plotly_dark',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='#1a1a1a',
    )
}

# KPI
total_sales = category_aggregated['sales_value'].sum()
total_orders = df_data['qty_ordered'].sum()
unique_customers = df_data['customer_id'].nunique()
aov = total_sales / total_orders

kpi_html = f"""
<div class="kpi-grid">
  <div class="kpi"><div class="kpi-label">Total Sales</div><div class="kpi-value">${total_sales:,.0f}</div></div>
  <div class="kpi"><div class="kpi-label">Total Orders</div><div class="kpi-value">{total_orders:,}</div></div>
  <div class="kpi"><div class="kpi-label">Unique Customers</div><div class="kpi-value">{unique_customers:,}</div></div>
  <div class="kpi"><div class="kpi-label">AOV</div><div class="kpi-value">${aov:,.0f}</div></div>
</div>
"""

# HTML layout
html_string = f"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TOKOPEDIA Dashboard</title>
<script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
<style>
  body {{
    font-family: Arial, sans-serif;
    background-color: #0f172a;
    color: white;
    margin: 0;
    padding: 20px;
  }}
  .header {{
    font-size: 18px;
    color: #93c5fd;
    margin-bottom: 20px;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px;
  }}
  .kpi {{
    background-color: #1a202c;
    padding: 20px;
    border-radius: 10px;
    box-shadow: 0 10px 30px rgba(0,0,0,.25);
    text-align: center;
  }}
  .kpi-label {{
    font-size: 16px;
    color: #93c5fd;
  }}
  .kpi-value {{
    font-size: 30px;
    font-weight: bold;
    color: #e5e7eb;
  }}
  section {{
    margin-top: 30px;
  }}
</style>
</head>
<body>

  <div class="header">
    <strong>Nama:</strong> Gilbeart Yustapa <br>
    <strong>NPM:</strong> 230712569 <br>
    <strong>UTS Visualisasi dan Interpretasi Data</strong>
  </div>

  <h1>TOKOPEDIA Dashboard</h1>
  <div>{kpi_html}</div>

  <section>
    <h2>Sales, Net Profit, and AOV by Category</h2>
    {pio.to_html(category_figure, full_html=False, include_plotlyjs=False)}
  </section>

  <section>
    <h2>Monthly Sales, Net Profit, and AOV</h2>
    {pio.to_html(time_series_figure, full_html=False, include_plotlyjs=False)}
  </section>

  <section>
    <h2>Sales Distribution by Category (Pie Chart)</h2>
    {pio.to_html(pie_chart_figure, full_html=False, include_plotlyjs=False)}
  </section>

  <section>
    <h2>Net Profit vs Sales Value</h2>
    {pio.to_html(line_figure, full_html=False, include_plotlyjs=False)}
  </section>

</body>
</html>
"""

# Save to HTML file
Path(OUT_HTML).write_text(html_string, encoding='utf-8')
print(f"Dashboard saved as '{Path(OUT_HTML).resolve()}'")
