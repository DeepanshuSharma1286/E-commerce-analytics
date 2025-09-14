# 📊 E-commerce Analytics Dashboard

A comprehensive, interactive e-commerce analytics dashboard built with Streamlit and Plotly. This dashboard showcases advanced data visualization techniques and business intelligence metrics perfect for your resume portfolio.

## 🚀 Features

### 📈 **Advanced Visualizations**
- **Funnel Analysis**: Area charts, classic funnels, and Sankey diagrams
- **Revenue & Conversion Trends**: Time series with 7-day moving averages
- **Geographic Analysis**: Interactive choropleth maps and country comparisons
- **Customer Demographics**: Age groups, device usage, and country distribution
- **A/B Testing**: Statistical comparison of conversion funnels
- **Forecasting**: 30-day revenue forecasting with seasonal patterns

### 🎯 **Key Performance Indicators**
- Total Revenue & Monthly Trends
- Average Order Value (AOV)
- Total Orders & Active Customers
- Month-to-Date Revenue
- Real-time metric updates

### 📊 **Interactive Dashboard**
- **Single Page Layout**: All visualizations in one view
- **Responsive Design**: Works on desktop and mobile
- **Real-time Data**: Synthetic but realistic e-commerce data
- **Professional Styling**: Clean, modern interface

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Quick Start

1. **Clone or download this repository**
   ```bash
   git clone <your-repo-url>
   cd resume-project
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Streamlit app**
   ```bash
   streamlit run dashboard.py
   ```

4. **Open your browser**
   - The app will automatically open at `http://localhost:8501`
   - If it doesn't open automatically, copy the URL from the terminal

## 📱 Dashboard Sections

### 1. **📊 KPI Metrics Row**
- **Total Revenue**: Sum of all transaction amounts
- **Orders**: Total number of orders placed
- **AOV**: Average Order Value calculation
- **Active Customers**: Unique customer count
- **MTD Revenue**: Month-to-date revenue total

### 2. **🎯 Funnel Analysis**
- **Funnel Area Chart**: Visual representation of conversion stages
- **Classic Funnel**: Traditional funnel visualization
- **Sankey Diagram**: Flow between conversion stages
- **A/B Test Comparison**: Side-by-side funnel comparison

### 3. **📈 Revenue & Conversion Trends**
- **Revenue Trends**: 7-day moving average of daily revenue
- **Order Trends**: 7-day moving average of daily orders
- **Conversion Rate**: 7-day moving average of conversion rates
- **Time Series Analysis**: Last 12 months of data

### 4. **🌍 Geography & Demographics**
- **World Map**: Interactive choropleth showing revenue by country
- **Demographics**: Age groups, device usage, and country distribution
- **Geographic Performance**: Revenue analysis by region

### 5. **🔍 Correlation Matrix**
- **Customer Metrics**: Correlation between demographics and spending
- **Pattern Recognition**: Identify relationships in customer data
- **Data Insights**: Visual correlation analysis

### 6. **📈 Forecasting**
- **30-Day Forecast**: Revenue prediction using seasonal naive method
- **Trend Analysis**: Historical vs predicted patterns
- **Seasonal Patterns**: Day-of-year based forecasting

## 📊 Data Structure

The dashboard uses synthetic e-commerce data including:

### **Customer Data**
- `customer_id`: Unique identifier
- `country`: Geographic location (8 countries)
- `age_group`: Demographic segmentation (6 age groups)
- `device`: Device type (Mobile, Desktop, Tablet)
- `first_purchase_date`: Customer acquisition date
- `total_orders`: Number of orders placed
- `total_spent`: Total amount spent

### **Transaction Data**
- `customer_id`: Links to customer data
- `order_date`: Transaction timestamp
- `amount`: Order value
- `country`: Geographic location
- `age_group`: Customer demographic
- `device`: Device used for purchase

### **Time Series Data**
- `date`: Daily timestamps (last 365 days)
- `revenue`: Daily revenue with seasonality
- `orders`: Daily order count
- `visitors`: Daily visitor count

## 🎨 Customization

### Modifying Data Parameters
```python
# Change total users in funnel
funnel_df, conversion_rates = generate_funnel(75000)  # Default: 50000

# Adjust data generation seed
customers, transactions, time_series = generate_comprehensive_data(123)  # Default: 42
```

### Adding New Visualizations
```python
def your_custom_chart(data):
    # Your visualization code here
    return fig

# Add to the dashboard
st.plotly_chart(your_custom_chart(data), use_container_width=True)
```

### Styling Customization
```python
# Modify page config
st.set_page_config(
    page_title="Your Custom Title",
    layout="wide",
    initial_sidebar_state="expanded"
)
```

## 🚀 Deployment Options

### Local Development
```bash
streamlit run dashboard.py
```

### Streamlit Cloud (Free)
1. Push code to GitHub
2. Connect to [Streamlit Cloud](https://streamlit.io/cloud)
3. Deploy with one click

### Docker Deployment
```dockerfile
FROM python:3.9-slim
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "dashboard.py"]
```

## 🔧 Technical Stack

- **Frontend**: Streamlit
- **Visualization**: Plotly Express & Graph Objects
- **Data Processing**: Pandas, NumPy
- **Styling**: Streamlit native components
- **Deployment**: Streamlit Cloud, Docker

## 📈 Business Value

- **Executive Dashboards**: High-level KPI monitoring
- **Marketing Analytics**: Campaign performance and ROI
- **Customer Insights**: Demographic and geographic analysis
- **Operational Metrics**: Revenue forecasting and trend analysis
- **Strategic Planning**: Data-driven decision making


## 📝 Code Structure

```
dashboard.py
├── Data Generation Functions
│   ├── generate_funnel()
│   └── generate_comprehensive_data()
├── Visualization Functions
│   ├── plotly_funnel_area()
│   ├── plotly_classic_funnel()
│   ├── plot_sankey_from_funnel()
│   ├── ab_funnel_plot()
│   ├── revenue_conversion_trends()
│   ├── plot_geographic_choropleth()
│   ├── plot_demographics()
│   ├── compute_kpis()
│   ├── plot_correlation_matrix()
│   └── simple_forecast()
└── Streamlit App
    ├── Page Configuration
    ├── KPI Metrics
    └── Visualization Sections
```

## 🔍 Key Functions Explained

### `generate_funnel(total_users=50000)`
Creates funnel data with realistic conversion rates:
- Landing: 100%
- Product View: 60%
- Add to Cart: 30%
- Checkout: 20%
- Purchase: 15%

### `generate_comprehensive_data(seed=42)`
Generates synthetic e-commerce data with:
- 10,000 customers across 8 countries
- 365 days of time series data
- Realistic seasonal patterns
- Demographic distributions

### `simple_forecast(time_series)`
Implements seasonal naive forecasting:
- Uses day-of-year patterns
- 30-day forecast horizon
- Combines historical and seasonal data

## 📊 Sample Output

The dashboard generates:
- **Interactive Charts**: 8+ different visualization types
- **Real-time KPIs**: 5 key performance indicators
- **Geographic Analysis**: World map with revenue data
- **Forecasting**: 30-day revenue predictions
- **Correlation Analysis**: Customer behavior patterns

## 🎨 Visual Features

- **Color Schemes**: Professional, accessible color palettes
- **Interactive Elements**: Hover tooltips, zoom, pan
- **Responsive Layout**: Adapts to different screen sizes
- **Clean Design**: Modern, business-ready interface

## 📝 License

This project is open source and available under the MIT License.

---
