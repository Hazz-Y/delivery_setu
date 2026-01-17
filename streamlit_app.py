import streamlit as st
import pandas as pd
import os
import matplotlib.pyplot as plt
import seaborn as sns

# Page Config
st.set_page_config(
    page_title="DeliverySetu - Risk Intelligence",
    page_icon="🚚",
    layout="wide"
)

# Constants
OUTPUT_CSV = r"D:\UIDAI_hackathon\DeliverySetu\output\zone_risk_output.csv"
PLOTS_DIR = r"D:\UIDAI_hackathon\DeliverySetu\output\plots"

# Helper Functions
@st.cache_data
def load_data():
    if not os.path.exists(OUTPUT_CSV):
        return None
    return pd.read_csv(OUTPUT_CSV)

def get_recommendation(risk_level):
    if risk_level == 'Low':
        return "✅ Normal COD allowed", "success"
    elif risk_level == 'Medium':
        return "⚠️ OTP verification recommended", "warning"
    else:
        return "🚫 Prepaid / Strict verification required", "error"

# Main App
def main():
    st.title("🚚 DeliverySetu – Geo-Risk Intelligence System")
    st.markdown("### using Aadhaar Enrolment & Update Trends")
    st.divider()

    df = load_data()
    
    if df is None:
        st.error("Data not found! Please run the `main_pipeline.py` script first to generate `output/zone_risk_output.csv`.")
        return

    # Sidebar - Filters
    st.sidebar.header("📍 Zone Selection")
    
    unique_states = sorted(df['state'].unique())
    selected_state = st.sidebar.selectbox("Select State", unique_states)
    
    unique_districts = sorted(df[df['state'] == selected_state]['district'].unique())
    selected_district = st.sidebar.selectbox("Select District", unique_districts)
    
    # Filter Data
    zone_data = df[(df['state'] == selected_state) & (df['district'] == selected_district)].iloc[0]
    
    # Main Dashboard
    
    # Row 1: KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    
    risk_level = zone_data['risk_level']
    rec_text, rec_color = get_recommendation(risk_level)
    
    with col1:
        st.metric("Risk Score", f"{zone_data['risk_score']:.2f}")
    with col2:
        st.metric("Risk Level", risk_level, delta_color="inverse")
    with col3:
        st.metric("Cluster ID", str(zone_data['cluster_id']))
    with col4:
        st.metric("Population Growth (Proxy)", f"{zone_data['enrolment_growth_rate']:.2f}")

    # Recommendation Banner
    if rec_color == "success":
        st.success(f"**Recommendation:** {rec_text}")
    elif rec_color == "warning":
        st.warning(f"**Recommendation:** {rec_text}")
    else:
        st.error(f"**Recommendation:** {rec_text}")
        
    st.divider()
    
    # Row 2: Detailed Metrics
    st.subheader("📊 Zone Metrics")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Address Update Rate", f"{zone_data['address_update_rate']:.3f}")
    m2.metric("Mobile Update Rate", f"{zone_data['mobile_update_rate']:.3f}")
    m3.metric("Biometric Update Rate", f"{zone_data['biometric_update_rate']:.3f}")
    m4.metric("Volatility Index", f"{zone_data['seasonal_volatility']:.3f}")

    st.divider()
    
    # Row 3: Visualizations
    st.subheader("📈 System-Wide Insights")
    
    tab1, tab2, tab3 = st.tabs(["Top Risky Zones", "Risk Distribution", "Cluster Analysis"])
    
    with tab1:
        img_path = os.path.join(PLOTS_DIR, "top_20_risky_districts.png")
        if os.path.exists(img_path):
            st.image(img_path, caption="Top 20 Risky Districts")
        else:
            st.warning("Plot not found.")
            
    with tab2:
        img_path = os.path.join(PLOTS_DIR, "risk_score_distribution.png")
        if os.path.exists(img_path):
            st.image(img_path, caption="Risk Score Distribution")
        else:
            st.warning("Plot not found.")
            
    with tab3:
        img_path = os.path.join(PLOTS_DIR, "cluster_scatter.png")
        if os.path.exists(img_path):
            st.image(img_path, caption="Cluster Scatter Plot")
        else:
            st.warning("Plot not found.")

    st.divider()
    st.markdown("### 📋 Full Dataset Explorer")
    st.dataframe(df)

if __name__ == "__main__":
    main()
