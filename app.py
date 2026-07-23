import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from prophet import Prophet
import warnings
warnings.filterwarnings('ignore')

# Page config
st.set_page_config(
    page_title="☕ Coffee Demand Forecasting",
    page_icon="☕",
    layout="wide"
)

# Load data
@st.cache_data
def load_data():
    df = pd.read_excel('Afficionado Coffee Roasters (1).xlsx')
    df['transaction_time'] = pd.to_datetime(df['transaction_time'], format='%H:%M:%S')
    df['hour'] = df['transaction_time'].dt.hour
    df['revenue'] = df['transaction_qty'] * df['unit_price']
    df['transaction_date'] = pd.to_datetime('2025-01-01') + pd.to_timedelta(
        df.groupby('store_id').cumcount() // 500, unit='D')
    return df

df = load_data()

# Title
st.title("☕ Afficionado Coffee Roasters")
st.subheader("📊 Demand Forecasting & Peak Analysis Dashboard")
st.markdown("---")

# KPI Cards
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("💰 Total Revenue", f"${df['revenue'].sum():,.0f}")
with col2:
    st.metric("🧾 Total Transactions", f"{len(df):,}")
with col3:
    st.metric("🏪 Total Stores", f"{df['store_location'].nunique()}")
with col4:
    peak_hour = df.groupby('hour')['transaction_qty'].sum().idxmax()
    st.metric("⏰ Peak Hour", f"{peak_hour}:00")

st.markdown("---")

# Sidebar filters
st.sidebar.title("🔧 Filters")
selected_store = st.sidebar.selectbox(
    "Select Store",
    ["All Stores"] + list(df['store_location'].unique())
)
metric = st.sidebar.radio("Select Metric", ["Revenue", "Quantity"])
forecast_days = st.sidebar.slider("Forecast Days", 7, 60, 30)

# Filter data
if selected_store != "All Stores":
    filtered_df = df[df['store_location'] == selected_store]
else:
    filtered_df = df

# Row 1 — Hourly + Store comparison
col1, col2 = st.columns(2)

with col1:
    st.subheader("⏰ Hourly Sales Pattern")
    hourly = filtered_df.groupby('hour')['transaction_qty'].sum().reset_index()
    fig = px.line(hourly, x='hour', y='transaction_qty',
                  markers=True, color_discrete_sequence=['#8B4513'])
    fig.update_layout(xaxis_title="Hour", yaxis_title="Quantity Sold")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("🏪 Store Comparison")
    if metric == "Revenue":
        store_data = df.groupby('store_location')['revenue'].sum().reset_index()
        fig2 = px.bar(store_data, x='store_location', y='revenue',
                      color_discrete_sequence=['#D2691E'])
    else:
        store_data = df.groupby('store_location')['transaction_qty'].sum().reset_index()
        fig2 = px.bar(store_data, x='store_location', y='transaction_qty',
                      color_discrete_sequence=['#D2691E'])
    st.plotly_chart(fig2, use_container_width=True)

# Row 2 — Heatmap
st.subheader("🔥 Peak Demand Heatmap")
heatmap_data = df.groupby(['store_location', 'hour'])['transaction_qty'].sum().unstack()
fig3 = px.imshow(heatmap_data,
                 color_continuous_scale='YlOrBr',
                 aspect='auto')
fig3.update_layout(xaxis_title="Hour of Day", yaxis_title="Store Location")
st.plotly_chart(fig3, use_container_width=True)

# Row 3 — Forecast
st.subheader(f"📈 {forecast_days}-Day Revenue Forecast")
daily_rev = filtered_df.groupby('transaction_date')['revenue'].sum().reset_index()
daily_rev = daily_rev.rename(columns={'transaction_date': 'ds', 'revenue': 'y'})

prophet_model = Prophet(daily_seasonality=True, weekly_seasonality=True,
                        yearly_seasonality=False)
prophet_model.fit(daily_rev)
future = prophet_model.make_future_dataframe(periods=forecast_days)
forecast = prophet_model.predict(future)

fig4 = go.Figure()
fig4.add_trace(go.Scatter(x=daily_rev['ds'], y=daily_rev['y'],
                           name='Actual', line=dict(color='brown')))
fig4.add_trace(go.Scatter(x=forecast['ds'], y=forecast['yhat'],
                           name='Forecast', line=dict(color='orange', dash='dash')))
fig4.add_trace(go.Scatter(x=forecast['ds'], y=forecast['yhat_upper'],
                           fill=None, line=dict(color='rgba(255,165,0,0.2)'),
                           name='Upper Bound'))
fig4.add_trace(go.Scatter(x=forecast['ds'], y=forecast['yhat_lower'],
                           fill='tonexty', line=dict(color='rgba(255,165,0,0.2)'),
                           name='Lower Bound'))
fig4.update_layout(xaxis_title="Date", yaxis_title="Revenue ($)")
st.plotly_chart(fig4, use_container_width=True)

# Row 4 - Product Analysis
col1, col2 = st.columns(2)
with col1:
    st.subheader("☕ Revenue by Category")
    cat_rev = df.groupby('product_category')['revenue'].sum().reset_index()
    fig5 = px.pie(cat_rev, values='revenue', names='product_category',
                  color_discrete_sequence=px.colors.sequential.Oranges)
    st.plotly_chart(fig5, use_container_width=True)

with col2:
    st.subheader("🏆 Top 10 Products")
    top_prod = df.groupby('product_type')['revenue'].sum().sort_values(
        ascending=False).head(10).reset_index()
    fig6 = px.bar(top_prod, x='revenue', y='product_type',
                  orientation='h', color_discrete_sequence=['#8B4513'])
    st.plotly_chart(fig6, use_container_width=True)

st.markdown("---")
st.success("✅ Dashboard by Vyshnavi | Afficionado Coffee Roasters | 2025")