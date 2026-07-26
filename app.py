import streamlit as st
import pandas as pd
import numpy as np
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
        'product_category': np.random.choice(['Coffee', 'Tea', 'Bakery', 'Chocolate'], n),
        'product_type': np.random.choice(['Barista Espresso', 'Chai tea', 'Drip coffee', 'Scone'], n),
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
    st.metric("🏪 Stores", "3")
with col4:
    peak = df.groupby('hour')['transaction_qty'].sum().idxmax()
    st.metric("⏰ Peak Hour", f"{peak}:00")

st.markdown("---")
st.sidebar.title("🔧 Filters")
store = st.sidebar.selectbox("Select Store", ["All Stores"] + list(df['store_location'].unique()))
filtered = df if store == "All Stores" else df[df['store_location'] == store]

st.subheader("⏰ Hourly Sales Pattern")
hourly = filtered.groupby('hour')['transaction_qty'].sum().reset_index()
hourly.columns = ['Hour', 'Quantity']
st.line_chart(hourly.set_index('Hour'))

st.subheader("🏪 Store Revenue")
store_data = df.groupby('store_location')['revenue'].sum().reset_index()
store_data.columns = ['Store', 'Revenue']
st.bar_chart(store_data.set_index('Store'))

st.subheader("☕ Revenue by Category")
cat = df.groupby('product_category')['revenue'].sum().reset_index()
cat.columns = ['Category', 'Revenue']
st.bar_chart(cat.set_index('Category'))

st.subheader("🏆 Top Products")
top = df.groupby('product_type')['revenue'].sum().sort_values(ascending=False).reset_index()
top.columns = ['Product', 'Revenue']
st.bar_chart(top.set_index('Product'))

st.markdown("---")
st.success("✅ Dashboard by Vyshnavi Bestha | Afficionado Coffee Roasters | 2026")
