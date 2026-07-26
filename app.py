import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(page_title="☕ Coffee Forecasting", page_icon="☕", layout="wide")

@st.cache_data
def load_data():
    np.random.seed(42)
    n = 5000
    df = pd.DataFrame({
        'transaction_qty': np.random.randint(1, 8, n),
        'unit_price': np.random.choice([2.5, 3.0, 3.5, 4.0, 4.5], n),
        'store_location': np.random.choice(['Lower Manhattan', "Hell's Kitchen", 'Astoria'], n),
        'product_category': np.random.choice(['Coffee', 'Tea', 'Bakery', 'Drinking Chocolate'], n),
        'product_type': np.random.choice(['Barista Espresso', 'Brewed Chai tea', 'Drip coffee', 'Scone'], n),
        'hour': np.random.randint(6, 21, n),
    })
    df['revenue'] = df['transaction_qty'] * df['unit_price']
    return df

df = load_data()

st.title("☕ Afficionado Coffee Roasters")
st.subheader("📊 Demand Forecasting & Peak Analysis Dashboard")
st.markdown("---")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("💰 Total Revenue", f"${df['revenue'].sum():,.0f}")
with col2:
    st.metric("🧾 Transactions", f"{len(df):,}")
with col3:
    st.metric("🏪 Stores", f"{df['store_location'].nunique()}")
with col4:
    peak = df.groupby('hour')['transaction_qty'].sum().idxmax()
    st.metric("⏰ Peak Hour", f"{peak}:00")

st.markdown("---")
st.sidebar.title("🔧 Filters")
store = st.sidebar.selectbox("Select Store", ["All Stores"] + list(df['store_location'].unique()))
metric = st.sidebar.radio("Metric", ["Revenue", "Quantity"])

filtered = df if store == "All Stores" else df[df['store_location'] == store]

col1, col2 = st.columns(2)
with col1:
    st.subheader("⏰ Hourly Sales")
    hourly = filtered.groupby('hour')['transaction_qty'].sum().reset_index()
    st.plotly_chart(px.line(hourly, x='hour', y='transaction_qty', markers=True, color_discrete_sequence=['#8B4513']), use_container_width=True)

with col2:
    st.subheader("🏪 Store Comparison")
    col_name = 'revenue' if metric == "Revenue" else 'transaction_qty'
    store_data = df.groupby('store_location')[col_name].sum().reset_index()
    st.plotly_chart(px.bar(store_data, x='store_location', y=col_name, color_discrete_sequence=['#D2691E']), use_container_width=True)

st.subheader("🔥 Peak Demand Heatmap")
heatmap = df.groupby(['store_location', 'hour'])['transaction_qty'].sum().unstack()
st.plotly_chart(px.imshow(heatmap, color_continuous_scale='YlOrBr', aspect='auto'), use_container_width=True)

col1, col2 = st.columns(2)
with col1:
    st.subheader("☕ Revenue by Category")
    cat = df.groupby('product_category')['revenue'].sum().reset_index()
    st.plotly_chart(px.pie(cat, values='revenue', names='product_category'), use_container_width=True)

with col2:
    st.subheader("🏆 Top Products")
    top = df.groupby('product_type')['revenue'].sum().sort_values(ascending=False).reset_index()
    st.plotly_chart(px.bar(top, x='revenue', y='product_type', orientation='h', color_discrete_sequence=['#8B4513']), use_container_width=True)

st.markdown("---")
st.success("✅ Dashboard by Vyshnavi Bestha | Afficionado Coffee Roasters | 2026")
