import streamlit as st
from stats_fetcher import get_top_nba_leaders, CURRENT_SEASON
from email_digest import send_daily_email

st.set_page_config(page_title="NBA Stat Leaders Dashboard", page_icon="🏀", layout="wide")

st.title("🏀 NBA League Leaders Dashboard")
st.caption(f"Live Regular Season Per-Game Leaders ({CURRENT_SEASON}) • Auto-emails daily at 8:00 AM")

# Sidebar controls
with st.sidebar:
    st.header("Settings")
    top_n = st.slider("Players per category", min_value=5, max_value=25, value=10)
    if st.button("Refresh Data Now"):
        st.cache_data.clear()
    st.divider()
    if st.button("Send Test Email Digest Now"):
        try:
            send_daily_email()
            st.success("Email sent!")
        except Exception as e:
            st.error(f"Email failed: {e}")

@st.cache_data(ttl=3600)
def load_cached_leaders(n: int):
    return get_top_nba_leaders(top_n=n)

with st.spinner("Fetching latest stats from NBA.com..."):
    leaders = load_cached_leaders(top_n)

# Render 6 categories in a 2x3 grid
categories = list(leaders.items())
for i in range(0, len(categories), 2):
    col1, col2 = st.columns(2)
    with col1:
        cat_name, df = categories[i]
        st.subheader(cat_name)
        st.dataframe(df, use_container_width=True)
    with col2:
        if i + 1 < len(categories):
            cat_name, df = categories[i + 1]
            st.subheader(cat_name)
            st.dataframe(df, use_container_width=True)
