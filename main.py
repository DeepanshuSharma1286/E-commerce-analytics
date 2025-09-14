# ecommerce_dashboard.py
"""
Comprehensive E-commerce Analytics Dashboard (single-file)
Features added:
- Comprehensive visualization dashboard with multiple chart types (Plotly + Matplotlib)
- Advanced funnel visualizations: Sankey, funnel area, classic funnel
- Revenue and conversion trend visualizations (interactive)
- Customer segmentation and cohort analysis
- Geographic and demographic visualizations (choropleth, bar charts)
- Performance metrics & KPI dashboard (calculation and display)
- Interactive heatmaps and correlation matrices
- Time series smoothing & simple forecasting (rolling + seasonal naive)

Notes:
- This script generates synthetic data (same approach as original) and builds interactive Plotly figures.
- Save this file and run in a Jupyter/VS Code environment to view Plotly interactive outputs.
- If running outside a Jupyter environment, use `fig.show()` calls which will open a browser window for Plotly charts.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# --------------------------------------------------
# 0. Style
# --------------------------------------------------
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

# --------------------------------------------------
# 1. Synthetic Data Generation (re-usable functions)
# --------------------------------------------------
np.random.seed(42)

def generate_funnel(total_users=50000):
    conversion_rates = {
        "Landing": 1.0,
        "Product View": 0.6,
        "Add to Cart": 0.3,
        "Checkout": 0.2,
        "Purchase": 0.15
    }
    stages = []
    users = []
    cur = total_users
    for s, r in conversion_rates.items():
        stages.append(s)
        users.append(int(cur))
        cur = cur * r
    df = pd.DataFrame({'Stage': stages, 'Users': users})
    df['Conversion Rate'] = df['Users'] / df['Users'].iloc[0]
    df['Drop-off'] = df['Users'].shift(1) - df['Users']
    df.loc[0, 'Drop-off'] = 0
    return df, conversion_rates


def generate_comprehensive_data(seed=42):
    np.random.seed(seed)
    total_users = 50000

    # Time series (last 12 months)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')

    base_revenue = 10000
    seasonal_factor = 1 + 0.3 * np.sin(2 * np.pi * np.arange(len(dates)) / 365)
    trend = np.linspace(1, 1.2, len(dates))
    noise = np.random.normal(1, 0.1, len(dates))
    daily_revenue = base_revenue * seasonal_factor * trend * noise

    # Demographics
    countries = ['USA', 'Canada', 'UK', 'Germany', 'France', 'Australia', 'Japan', 'Brazil']
    country_weights = [0.35, 0.15, 0.12, 0.10, 0.08, 0.07, 0.08, 0.05]

    age_groups = ['18-24', '25-34', '35-44', '45-54', '55-64', '65+']
    age_weights = [0.15, 0.30, 0.25, 0.15, 0.10, 0.05]

    devices = ['Mobile', 'Desktop', 'Tablet']
    device_weights = [0.65, 0.30, 0.05]

    n_customers = 10000
    customers = pd.DataFrame({
        'customer_id': range(1, n_customers + 1),
        'country': np.random.choice(countries, n_customers, p=country_weights),
        'age_group': np.random.choice(age_groups, n_customers, p=age_weights),
        'device': np.random.choice(devices, n_customers, p=device_weights),
        'first_purchase_date': np.random.choice(dates, n_customers),
        'total_orders': np.random.poisson(3, n_customers),
        'total_spent': np.random.gamma(2, 50, n_customers)
    })

    # Transactions
    transactions = []
    for _, customer in customers.iterrows():
        n_orders = int(customer['total_orders'])
        for _ in range(n_orders):
            order_date = customer['first_purchase_date'] + timedelta(days=np.random.randint(0, 300))
            if order_date <= end_date:
                transactions.append({
                    'customer_id': customer['customer_id'],
                    'order_date': order_date,
                    'amount': float(np.random.gamma(2, 50)),
                    'country': customer['country'],
                    'age_group': customer['age_group'],
                    'device': customer['device']
                })
    transactions_df = pd.DataFrame(transactions)

    # Time series for dashboard
    time_series = pd.DataFrame({
        'date': dates,
        'revenue': daily_revenue,
        'orders': np.random.poisson(50, len(dates)),
        'visitors': np.random.poisson(1000, len(dates))
    })

    return customers, transactions_df, time_series

# Generate data
funnel_df, conversion_rates = generate_funnel()
customers, transactions, time_series = generate_comprehensive_data()

# --------------------------------------------------
# 2. Basic Funnel Visualization (matplotlib) - kept for familiarity
# --------------------------------------------------

def plot_basic_funnel(df):
    plt.figure(figsize=(8, 6))
    plt.barh(df['Stage'], df['Users'], color='skyblue')
    plt.xlabel('Number of Users')
    plt.title('E-commerce Funnel Visualization')
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()

# --------------------------------------------------
# 3. Advanced Funnel Visualizations (Plotly)
#    - Funnel Area
#    - Sankey between stages
#    - Classic Plotly Funnel
# --------------------------------------------------

def plotly_funnel_area(df):
    fig = px.funnel_area(df, names='Stage', values='Users', title='Funnel Area: Stage Distribution')
    return fig


def plotly_classic_funnel(df):
    fig = px.funnel(df, x='Users', y='Stage', title='Classic Funnel (Plotly)')
    return fig


def plot_sankey_from_funnel(df):
    # Create simple sankey where each stage flows to the next
    labels = df['Stage'].tolist()
    source = list(range(len(labels) - 1))  # 0->1, 1->2, ...
    target = list(range(1, len(labels)))
    value = df['Users'][:-1].tolist()

    sankey = go.Figure(data=[go.Sankey(
        node=dict(label=labels, pad=15, thickness=20),
        link=dict(source=source, target=target, value=value)
    )])
    sankey.update_layout(title_text='Sankey: Funnel flow', font_size=12)
    return sankey

# --------------------------------------------------
# 4. A/B Test Funnel Comparison (Plotly)
# --------------------------------------------------

def ab_funnel_plot(total_users=50000, rates_A=None, rates_B=None):
    if rates_A is None:
        rates_A = conversion_rates
    if rates_B is None:
        rates_B = {
            "Landing": 1.0,
            "Product View": 0.65,
            "Add to Cart": 0.35,
            "Checkout": 0.25,
            "Purchase": 0.18
        }

    def gen(total, rates):
        cur = total
        out = []
        for k, r in rates.items():
            out.append(int(cur))
            cur = cur * r
        return out

    df_AB = pd.DataFrame({
        'Stage': list(rates_A.keys()),
        'Group A': gen(total_users, rates_A),
        'Group B': gen(total_users, rates_B)
    })
    df_m = df_AB.melt(id_vars=['Stage'], value_vars=['Group A', 'Group B'], var_name='Group', value_name='Users')
    fig = px.funnel(df_m, x='Users', y='Stage', color='Group', title='A/B Funnel Comparison')
    return fig

# --------------------------------------------------
# 5. Revenue & Conversion Trend Visualizations
#    - Rolling averages, conversion rate time series
# --------------------------------------------------

def revenue_conversion_trends(time_series):
    ts = time_series.copy()
    ts['date'] = pd.to_datetime(ts['date'])
    ts.set_index('date', inplace=True)
    ts['revenue_7d'] = ts['revenue'].rolling(7, min_periods=1).mean()
    ts['orders_7d'] = ts['orders'].rolling(7, min_periods=1).mean()
    ts['visitors_7d'] = ts['visitors'].rolling(7, min_periods=1).mean()
    ts['conversion_rate'] = ts['orders'] / ts['visitors']
    ts['conversion_7d'] = ts['conversion_rate'].rolling(7, min_periods=1).mean()

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
                        subplot_titles=["Revenue & Orders (7-day MA)", "Conversion Rate (7-day MA)"])

    fig.add_trace(go.Scatter(x=ts.index, y=ts['revenue_7d'], name='Revenue (7d MA)'), row=1, col=1)
    fig.add_trace(go.Scatter(x=ts.index, y=ts['orders_7d'], name='Orders (7d MA)', yaxis='y2'), row=1, col=1)

    fig.add_trace(go.Scatter(x=ts.index, y=ts['conversion_7d'], name='Conversion Rate (7d)'), row=2, col=1)

    fig.update_layout(height=700, title_text='Revenue & Conversion Trends')
    return fig

# --------------------------------------------------
# 6. Customer Segmentation (RFM-style) & Cohort Analysis
# --------------------------------------------------

def compute_rfm(transactions, reference_date=None):
    if reference_date is None:
        reference_date = transactions['order_date'].max() + pd.Timedelta(days=1)
    trx = transactions.copy()
    trx['order_date'] = pd.to_datetime(trx['order_date'])
    rfm = trx.groupby('customer_id').agg({
        'order_date': lambda x: (reference_date - x.max()).days,
        'order_date': 'count',
        'amount': 'sum'
    })
    # Fix aggregation column names
    rfm.columns = ['recency', 'frequency', 'monetary']
    # Simple scoring
    rfm['r_score'] = pd.qcut(rfm['recency'], 4, labels=[4,3,2,1])
    rfm['f_score'] = pd.qcut(rfm['frequency'].rank(method='first'), 4, labels=[1,2,3,4])
    rfm['m_score'] = pd.qcut(rfm['monetary'], 4, labels=[1,2,3,4])
    rfm['RFM_Segment'] = rfm['r_score'].astype(str) + rfm['f_score'].astype(str) + rfm['m_score'].astype(str)
    rfm['RFM_Score'] = rfm[['r_score','f_score','m_score']].astype(int).sum(axis=1)
    return rfm.reset_index()


def cohort_analysis(transactions):
    tx = transactions.copy()
    tx['order_date'] = pd.to_datetime(tx['order_date'])
    tx['order_month'] = tx['order_date'].dt.to_period('M')
    # Cohort month = first month of customer's first order
    first_order = tx.groupby('customer_id')['order_date'].min().dt.to_period('M')
    tx = tx.join(first_order, on='customer_id', rsuffix='_cohort')
    tx.rename(columns={'order_date_cohort':'cohort_month'}, inplace=True)
    tx['cohort_month'] = tx['cohort_month'].dt.to_timestamp()
    tx['order_month_ts'] = tx['order_date'].dt.to_timestamp()
    cohort = tx.groupby(['cohort_month','order_month_ts']).agg({'customer_id':'nunique'}).reset_index()
    cohort['period_number'] = ((cohort['order_month_ts'].dt.year - cohort['cohort_month'].dt.year) * 12 +
                               (cohort['order_month_ts'].dt.month - cohort['cohort_month'].dt.month) + 1)
    cohort_pivot = cohort.pivot_table(index='cohort_month', columns='period_number', values='customer_id')
    cohort_retention = cohort_pivot.divide(cohort_pivot.iloc[:,0], axis=0)
    return cohort_retention

# --------------------------------------------------
# 7. Geographic & Demographic Visualizations
# --------------------------------------------------

def plot_geographic_choropleth(transactions):
    geo = transactions.groupby('country').agg({'amount':'sum','customer_id':'nunique'}).reset_index()
    geo.rename(columns={'amount':'total_revenue', 'customer_id':'unique_customers'}, inplace=True)
    # Use country names directly with Plotly
    fig = px.choropleth(geo, locations='country', locationmode='country names',
                        color='total_revenue', hover_name='country',
                        title='Revenue by Country')
    return fig


def plot_demographics(customers):
    fig = make_subplots(rows=1, cols=3, subplot_titles=['Age Groups','Devices','Top Countries'])
    age = customers['age_group'].value_counts().sort_index()
    dev = customers['device'].value_counts()
    top_c = customers['country'].value_counts().nlargest(6)

    fig.add_trace(go.Bar(x=age.index, y=age.values, name='Age Groups'), row=1, col=1)
    fig.add_trace(go.Bar(x=dev.index, y=dev.values, name='Devices'), row=1, col=2)
    fig.add_trace(go.Bar(x=top_c.index, y=top_c.values, name='Top Countries'), row=1, col=3)

    fig.update_layout(height=450, showlegend=False, title_text='Demographic Breakdown')
    return fig

# --------------------------------------------------
# 8. KPI Dashboard (summary metrics)
# --------------------------------------------------

def compute_kpis(transactions, time_series):
    total_revenue = transactions['amount'].sum()
    total_orders = len(transactions)
    avg_order_value = total_revenue / total_orders if total_orders else 0
    active_customers = transactions['customer_id'].nunique()
    latest = time_series.iloc[-1]
    monthly_revenue = time_series.set_index('date').resample('M')['revenue'].sum()
    mtd_revenue = monthly_revenue.iloc[-1]
    kpis = {
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'avg_order_value': avg_order_value,
        'active_customers': active_customers,
        'mtd_revenue': mtd_revenue
    }
    return kpis

# Quick textual KPI display using print (can be adapted to a dashboard UI)

def print_kpis(kpis):
    print("----- KPIs -----")
    print(f"Total Revenue: ${kpis['total_revenue']:,.2f}")
    print(f"Total Orders: {kpis['total_orders']:,}")
    print(f"Avg Order Value: ${kpis['avg_order_value']:,.2f}")
    print(f"Active Customers: {kpis['active_customers']:,}")
    print(f"MTD Revenue: ${kpis['mtd_revenue']:,.2f}")

# --------------------------------------------------
# 9. Heatmaps & Correlation Matrices
# --------------------------------------------------

def plot_correlation_matrix(customers, transactions, time_series):
    # Create a combined summary table
    cust_agg = transactions.groupby('customer_id').agg({'amount':'sum', 'order_date':'count'}).rename(columns={'order_date':'orders'})
    merged = customers.set_index('customer_id').join(cust_agg, how='left').fillna(0)
    # Turn categorical to codes for correlation
    corr_df = merged[['country','age_group','device','orders','amount']].copy()
    for col in ['country','age_group','device']:
        corr_df[col] = pd.Categorical(corr_df[col]).codes
    corr = corr_df.corr()

    # Plot a heatmap using Plotly
    fig = px.imshow(corr, x=corr.columns, y=corr.columns, text_auto='.2f', title='Correlation Matrix')
    return fig

# --------------------------------------------------
# 10. Time Series & Forecasting (simple methods)
#    - Rolling mean forecast
#    - Seasonal naive
# --------------------------------------------------

def simple_forecast(time_series, horizon_days=30):
    ts = time_series.copy()
    ts = ts.set_index('date')
    ts.index = pd.to_datetime(ts.index)
    # Use 7-day rolling mean as forecast baseline
    last_date = ts.index.max()
    mean_7 = ts['revenue'].rolling(7, min_periods=1).mean().iloc[-1]
    # Seasonal naive: use same day-of-year average
    ts['doy'] = ts.index.dayofyear
    seasonal = ts.groupby('doy')['revenue'].mean()

    future_dates = [last_date + pd.Timedelta(days=i) for i in range(1, horizon_days+1)]
    future_doys = [d.dayofyear for d in future_dates]
    forecast_vals = [float(seasonal.get(doy, mean_7)) for doy in future_doys]

    forecast_df = pd.DataFrame({'date': future_dates, 'forecast_revenue': forecast_vals})

    # Combine for plotting
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ts.index, y=ts['revenue'], name='Actual'))
    fig.add_trace(go.Scatter(x=forecast_df['date'], y=forecast_df['forecast_revenue'], name='Forecast (seasonal naive)'))
    fig.update_layout(title='Revenue Forecast (Simple Seasonal Naive)', xaxis_title='Date', yaxis_title='Revenue')
    return fig, forecast_df

# --------------------------------------------------
# 11. Dashboard assembly helpers (create multiple figures)
# --------------------------------------------------

def build_all_figures():
    figs = {}
    # Funnel variants
    figs['matplotlib_funnel'] = None  # kept for local plotting
    figs['plotly_funnel_area'] = plotly_funnel_area(funnel_df)
    figs['plotly_classic_funnel'] = plotly_classic_funnel(funnel_df)
    figs['sankey_funnel'] = plot_sankey_from_funnel(funnel_df)

    # A/B
    figs['ab_funnel'] = ab_funnel_plot()

    # Trends
    figs['revenue_trends'] = revenue_conversion_trends(time_series)

    # Geo & demo
    figs['geo_choropleth'] = plot_geographic_choropleth(transactions)
    figs['demographics'] = plot_demographics(customers)

    # RFM and Cohorts
    rfm = compute_rfm(transactions)
    figs['rfm_table'] = rfm
    cohort = cohort_analysis(transactions)
    figs['cohort_heatmap'] = px.imshow(cohort.fillna(0).round(3), title='Cohort Retention (rows=cohort, cols=month index)')

    # Correlation
    figs['correlation'] = plot_correlation_matrix(customers, transactions, time_series)

    # Forecast
    figs['forecast'], figs['forecast_df'] = simple_forecast(time_series)

    # KPIs
    figs['kpis'] = compute_kpis(transactions, time_series)

    return figs

# --------------------------------------------------
# 12. Example usage: generate and show a subset of the dashboard
# --------------------------------------------------
if __name__ == '__main__':
    # Build figures dictionary
    figs = build_all_figures()

    # Print KPIs to terminal
    print_kpis(figs['kpis'])

    # Show a few interactive figures (uncomment those you want to open)
    figs['plotly_funnel_area'].show()
    figs['plotly_classic_funnel'].show()
    figs['sankey_funnel'].show()
    figs['ab_funnel'].show()
    figs['revenue_trends'].show()
    figs['geo_choropleth'].show()
    figs['demographics'].show()
    figs['cohort_heatmap'].show()
    figs['correlation'].show()
    figs['forecast'].show()

    # If you prefer Matplotlib static funnel
    plot_basic_funnel(funnel_df)

    # Save forecast table to CSV for quick export
    figs['forecast_df'].to_csv('forecast_next_30_days.csv', index=False)
    print('\nForecast saved to forecast_next_30_days.csv')

# End of file
