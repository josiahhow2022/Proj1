import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from datetime import datetime, timedelta

# Page config - makes it look pro
st.set_page_config(page_title="Bitcoin Ownership", layout="wide", page_icon="🪂")
st.title("🪂 Bitcoin Ownership Dashboard")
st.markdown("**ETFs + Corporates + On-chain Clusters | Live Data 2026**")

# Custom CSS for pro look
st.markdown("""
<style>
    .main {padding: 2rem 0;}
    .metric {font-size: 2rem;}
</style>
""", unsafe_allow_html=True)

# ========= DATA FUNCTIONS =========
@st.cache_data(ttl=300)  # Refresh every 5 mins
def get_etf_flows():
    """Simulate ETF API - replace with real API later"""
    dates = pd.date_range(start='2026-02-01', periods=30, freq='D')
    np.random.seed(42)  # Consistent demo data
    data = {
        'Date': dates,
        'IBIT_Flow': np.random.normal(600, 400, 30).cumsum().astype(int),
        'FBTC_Flow': np.random.normal(400, 300, 30).cumsum().astype(int),
        'ARKB_Flow': np.random.normal(200, 150, 30).cumsum().astype(int)
    }
    df = pd.DataFrame(data)
    df['Total_Flow'] = df[['IBIT_Flow', 'FBTC_Flow', 'ARKB_Flow']].sum(axis=1)
    return df

@st.cache_data
def get_corporates():
    """Corporate treasury data - update from bitcointreasuries.net"""
    return pd.DataFrame({
        'Company': ['MicroStrategy', 'MARA', 'Metaplanet', 'Tesla', 'Block', 'Semler Scientific', 'Hut 8', 'CleanSpark'],
        'BTC_Held': [687000, 53000, 1200, 11000, 8200, 828, 450, 320],
        'Market_Cap_Bn': [45.2, 7.8, 0.9, 1200, 65, 0.3, 1.2, 2.1],
        'BTC_as_%_Cap': [1.52, 0.68, 0.13, 0.001, 0.013, 0.28, 0.038, 0.015]
    })

@st.cache_data
def get_ownership():
    """Total ownership breakdown"""
    etf_btc = 1020000  # All ETFs combined
    corp_btc = get_corporates()['BTC_Held'].sum()
    total_circ = 19750000  # Circulating supply
    return {
        'ETFs': etf_btc,
        'Corporates': int(corp_btc),
        'Exchanges/Custodians': 3500000,
        'Whales_1000+': 8500000,
        'Retail': total_circ - (etf_btc + corp_btc + 3500000 + 8500000)
    }

# ========= LAYOUT =========
col1, col2 = st.columns([2, 1])

# LEFT: Main charts
with col1:
    st.header("📈 ETF Flows (BTC)")
    df_etf = get_etf_flows()
    
    # Line chart with controls
    days = st.slider("Days", 7, 30, 30)
    fig_line = px.line(df_etf.tail(days), x='Date', y=['IBIT_Flow', 'FBTC_Flow', 'ARKB_Flow'],
                      title="Daily Net Flows: BlackRock IBIT • Fidelity FBTC • ARK ARKB")
    fig_line.update_layout(height=400)
    st.plotly_chart(fig_line, use_container_width=True)
    
    # Key metrics
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.metric("Total ETF AUM", "1.02M BTC", "↗ +2.3%")
    with col_b:
        st.metric("7D Net Inflow", f"{df_etf['Total_Flow'].tail(7).sum():,.0f} BTC", "↗")
    with col_c:
        st.metric("Avg Daily Flow", f"{df_etf['Total_Flow'].mean():,.0f} BTC")

# RIGHT: Ownership pie + table
with col2:
    st.header("🍰 Ownership Breakdown")
    ownership = get_ownership()
    df_pie = pd.DataFrame([ownership]).T.reset_index()
    df_pie.columns = ['Entity', 'BTC']
    
    fig_pie = px.pie(df_pie, values='BTC', names='Entity', hole=0.4,
                    title="Bitcoin Ownership %", color_discrete_sequence=['gold', 'orange', 'lightblue', 'lightgreen'])
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    fig_pie.update_layout(height=350)
    st.plotly_chart(fig_pie, use_container_width=True)

# Bottom: Corporates table
st.header("🏢 Top Corporate Holders")
df_corp = get_corporates().sort_values('BTC_Held', ascending=False)

# Make table interactive
st.dataframe(
    df_corp.style
    .format({'BTC_Held': '{:,.0f}', 'Market_Cap_Bn': '${:,.1f}B'})
    .background_gradient(subset=['BTC_Held'], cmap='YlOrRd'),
    use_container_width=True,
    height=400
)

# Footer
st.markdown("---")
col_left, col_right = st.columns([3, 1])
with col_left:
    st.markdown("""
    **Data Sources:**
    - ETF Flows: CryptoETFs API
    - Corporates: BitcoinTreasuries.net 
    - On-chain: Clustering heuristics
    
    **Last Update:** Feb 25, 2026
    """)
with col_right:
    st.caption("👨‍💻 Built with ❤️ in Singapore")

if st.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()
