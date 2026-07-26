import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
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

col1, col2 = st.columns(2)
with col1:
    st.subheader("⏰ Hourly Sales Pattern")
    hourly = filtered.groupby('hour')['transaction_qty'].sum()
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(hourly.index, hourly.values, marker='o', color='#8B4513', linewidth=2)
    ax.fill_between(hourly.index, hourly.values, alpha=0.3, color='orange')
    ax.set_xlabel('Hour')
    ax.set_ylabel('Quantity')
    ax.grid(True, alpha=0.3)
    st.pyplot(fig)

with col2:
    st.subheader("🏪 Store Revenue")
    store_data = df.groupby('store_location')['revenue'].sum()
    fig2, ax2 = plt.subplots(figsize=(8, 4))
    ax2.bar(store_data.index, store_data.values, color=['#8B4513', '#D2691E', '#A0522D'])
    ax2.set_ylabel('Revenue ($)')
    plt.xticks(rotation=15)
    st.pyplot(fig2)

st.subheader("🔥 Peak Demand Heatmap")
heatmap = df.groupby(['store_location', 'hour'])['transaction_qty'].sum().unstack()
fig3, ax3 = plt.subplots(figsize=(14, 3))
import seaborn as sns
sns.heatmap(heatmap, cmap='YlOrBr', annot=False, ax=ax3)
ax3.set_xlabel('Hour')
st.pyplot(fig3)

col1, col2 = st.columns(2)
with col1:
    st.subheader("☕ Revenue by Category")
    cat = df.groupby('product_category')['revenue'].sum()
    fig4, ax4 = plt.subplots(figsize=(6, 6))
    ax4.pie(cat.values, labels=cat.index, autopct='%1.1f%%', colors=['#8B4513','#D2691E','#A0522D','#6F4E37'])
    st.pyplot(fig4)

with col2:
    st.subheader("🏆 Top Products")
    top = df.groupby('product_type')['revenue'].sum().sort_values()
    fig5, ax5 = plt.subplots(figsize=(6, 4))
    ax5.barh(top.index, top.values, color='#8B4513')
    ax5.set_xlabel('Revenue ($)')
    st.pyplot(fig5)

st.markdown("---")
st.success("✅ Dashboard by Vyshnavi Bestha | Afficionado Coffee Roasters | 2026")
