# ecommerce_dashboard_streamlit.py
"""
Streamlit E-commerce Analytics Dashboard

Features:
- Funnel visualizations (area, classic, Sankey, A/B)
- Revenue & conversion trends (with rolling averages)
- Customer segmentation (RFM) & cohort analysis
- Geographic & demographic breakdowns
- KPIs (summary metrics)
- Correlation matrix
- Simple forecasting (seasonal naive)

Run with:
    streamlit run ecommerce_dashboard_streamlit.py
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# --------------------------------------------------
# 1. Synthetic Data Generation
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
    stages, users = [], []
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
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')

    base_revenue = 10000
    seasonal_factor = 1 + 0.3 * np.sin(2 * np.pi * np.arange(len(dates)) / 365)
    trend = np.linspace(1, 1.2, len(dates))
    noise = np.random.normal(1, 0.1, len(dates))
    daily_revenue = base_revenue * seasonal_factor * trend * noise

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

    time_series = pd.DataFrame({
        'date': dates,
        'revenue': daily_revenue,
        'orders': np.random.poisson(50, len(dates)),
        'visitors': np.random.poisson(1000, len(dates))
    })
    return customers, transactions_df, time_series

funnel_df, conversion_rates = generate_funnel()
customers, transactions, time_series = generate_comprehensive_data()

# --------------------------------------------------
# 2. Dashboard Functions
# --------------------------------------------------

def plotly_funnel_area(df):
    return px.funnel_area(df, names='Stage', values='Users', title='Funnel Area')

def plotly_classic_funnel(df):
    return px.funnel(df, x='Users', y='Stage', title='Classic Funnel')

def plot_sankey_from_funnel(df):
    labels = df['Stage'].tolist()
    source = list(range(len(labels) - 1))
    target = list(range(1, len(labels)))
    value = df['Users'][:-1].tolist()
    sankey = go.Figure(data=[go.Sankey(node=dict(label=labels, pad=15, thickness=20), link=dict(source=source, target=target, value=value))])
    sankey.update_layout(title_text='Sankey: Funnel flow')
    return sankey

def ab_funnel_plot():
    rates_B = {"Landing":1.0,"Product View":0.65,"Add to Cart":0.35,"Checkout":0.25,"Purchase":0.18}
    def gen(total, rates):
        cur=total; out=[]
        for r in rates.values(): out.append(int(cur)); cur*=r
        return out
    df_AB = pd.DataFrame({
        'Stage': list(conversion_rates.keys()),
        'Group A': gen(50000, conversion_rates),
        'Group B': gen(50000, rates_B)
    })
    df_m = df_AB.melt(id_vars=['Stage'], value_vars=['Group A','Group B'], var_name='Group', value_name='Users')
    return px.funnel(df_m, x='Users', y='Stage', color='Group', title='A/B Funnel')

def revenue_conversion_trends(time_series):
    ts = time_series.copy()
    ts['date']=pd.to_datetime(ts['date'])
    ts.set_index('date', inplace=True)
    ts['revenue_7d']=ts['revenue'].rolling(7,min_periods=1).mean()
    ts['orders_7d']=ts['orders'].rolling(7,min_periods=1).mean()
    ts['visitors_7d']=ts['visitors'].rolling(7,min_periods=1).mean()
    ts['conversion_rate']=ts['orders']/ts['visitors']
    ts['conversion_7d']=ts['conversion_rate'].rolling(7,min_periods=1).mean()

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, subplot_titles=["Revenue & Orders","Conversion Rate"])
    fig.add_trace(go.Scatter(x=ts.index,y=ts['revenue_7d'],name='Revenue 7d'),row=1,col=1)
    fig.add_trace(go.Scatter(x=ts.index,y=ts['orders_7d'],name='Orders 7d'),row=1,col=1)
    fig.add_trace(go.Scatter(x=ts.index,y=ts['conversion_7d'],name='Conversion 7d'),row=2,col=1)
    return fig

def plot_geographic_choropleth(transactions):
    geo = transactions.groupby('country').agg({'amount':'sum'}).reset_index()
    return px.choropleth(geo, locations='country', locationmode='country names', color='amount', hover_name='country', title='Revenue by Country')

def plot_demographics(customers):
    fig = make_subplots(rows=1, cols=3, subplot_titles=['Age','Device','Country'])
    age = customers['age_group'].value_counts().sort_index()
    dev = customers['device'].value_counts()
    top_c = customers['country'].value_counts().nlargest(6)
    fig.add_trace(go.Bar(x=age.index,y=age.values,name='Age'),row=1,col=1)
    fig.add_trace(go.Bar(x=dev.index,y=dev.values,name='Device'),row=1,col=2)
    fig.add_trace(go.Bar(x=top_c.index,y=top_c.values,name='Country'),row=1,col=3)
    return fig

def compute_kpis(transactions,time_series):
    total_revenue=transactions['amount'].sum()
    total_orders=len(transactions)
    avg_order_value=total_revenue/total_orders if total_orders else 0
    active_customers=transactions['customer_id'].nunique()
    mtd_revenue=time_series.set_index('date').resample('ME')['revenue'].sum().iloc[-1]
    return {"Total Revenue":total_revenue,"Orders":total_orders,"AOV":avg_order_value,"Active Customers":active_customers,"MTD Revenue":mtd_revenue}

def plot_correlation_matrix(customers,transactions):
    cust_agg = transactions.groupby('customer_id').agg({'amount':'sum'}).rename(columns={'amount':'spend'})
    merged = customers.set_index('customer_id').join(cust_agg, how='left').fillna(0)
    corr_df = merged[['country','age_group','device','spend']].copy()
    for col in ['country','age_group','device']:
        corr_df[col]=pd.Categorical(corr_df[col]).codes
    return px.imshow(corr_df.corr(), text_auto=True, title='Correlation Matrix')

def simple_forecast(time_series):
    ts=time_series.copy(); ts.set_index('date', inplace=True)
    last_date=ts.index.max()
    seasonal=ts.groupby(ts.index.dayofyear)['revenue'].mean()
    future=[last_date+timedelta(days=i) for i in range(1,31)]
    forecast=[float(seasonal.get(d.dayofyear,ts['revenue'].mean())) for d in future]
    forecast_df=pd.DataFrame({'date':future,'forecast':forecast})
    fig=go.Figure()
    fig.add_trace(go.Scatter(x=ts.index,y=ts['revenue'],name='Actual'))
    fig.add_trace(go.Scatter(x=forecast_df['date'],y=forecast_df['forecast'],name='Forecast'))
    return fig

# --------------------------------------------------
# 3. Streamlit App
# --------------------------------------------------

st.set_page_config(page_title="E-commerce Dashboard", layout="wide")
st.title("📊 E-commerce Analytics Dashboard")

# KPIs
kpis = compute_kpis(transactions, time_series)
cols = st.columns(len(kpis))
for i,(k,v) in enumerate(kpis.items()):
    cols[i].metric(k, f"{v:,.0f}" if isinstance(v,(int,float)) else str(v))

# Layout sections
st.subheader("Funnels")
col1,col2,col3 = st.columns(3)
col1.plotly_chart(plotly_funnel_area(funnel_df), use_container_width=True)
col2.plotly_chart(plotly_classic_funnel(funnel_df), use_container_width=True)
col3.plotly_chart(plot_sankey_from_funnel(funnel_df), use_container_width=True)
st.plotly_chart(ab_funnel_plot(), use_container_width=True)

st.subheader("Revenue & Conversion Trends")
st.plotly_chart(revenue_conversion_trends(time_series), use_container_width=True)

st.subheader("Geography & Demographics")
col1,col2=st.columns([2,1])
col1.plotly_chart(plot_geographic_choropleth(transactions), use_container_width=True)
col2.plotly_chart(plot_demographics(customers), use_container_width=True)

st.subheader("Correlation Matrix")
st.plotly_chart(plot_correlation_matrix(customers, transactions), use_container_width=True)

st.subheader("Forecasting")
st.plotly_chart(simple_forecast(time_series), use_container_width=True)

