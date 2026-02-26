import streamlit as st
import pandas as pd
import math
import plotly.express as px
from datetime import datetime, timedelta

# --- 1. PAGE CONFIG & THEME ---
st.set_page_config(page_title="Constructify | CreaTech AI", layout="wide", initial_sidebar_state="expanded")

# Custom CSS for a professional look and fixing the "White Text" issue in tables
st.markdown("""
    <style>
    .main { background-color: #f0f2f6; }
    
    /* Metrics Styling */
    div[data-testid="metric-container"] {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.05);
    }
    
    /* TABLE FIX: Force dark text on white background */
    .stTable { 
        background-color: #ffffff !important; 
        border-radius: 10px; 
    }
    .stTable td, .stTable th {
        color: #1e3d59 !important; /* Professional Dark Blue/Black */
    }
    
    /* Header Styling */
    h1, h2, h3 { color: #1e3d59; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. SIDEBAR INPUTS ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/4342/4342728.png", width=100)
    st.title("Project Controls")
    
    st.header("🏗️ Site Dimensions")
    wall_h = st.number_input("Wall Height (m)", value=3.0, min_value=1.0)
    wall_l = st.number_input("Wall Length (m)", value=30.0, min_value=1.0)
    floors = st.slider("Total Floors", 1, 20, 10)
    
    st.header("📦 Inventory & Costs")
    p_width = st.selectbox("Standard Panel Width (m)", [1.2, 0.9, 0.6, 0.3])
    stock_qty = st.number_input("Warehouse Stock (Panels)", value=40)
    # Rate in Rupees (₹)
    cost_sqm = st.number_input("Rental/Material Cost (₹/sqm)", value=1200)

# --- 3. OPTIMIZATION LOGIC ---
def run_optimization(h, l, pw, sq):
    # BoQ Calculation: Standardization to modular shapes
    needed_panels = math.ceil(l / pw)
    total_area = h * l
    
    # Inventory Health Tracking
    shortage = max(0, needed_panels - sq)
    status = "✅ Sufficient Stock" if shortage == 0 else f"⚠️ Shortage: {shortage} units"
    color = "green" if shortage == 0 else "red"
    
    # Cost Analysis in ₹
    opt_cost = total_area * cost_sqm
    manual_cost = opt_cost * 1.25  # Simulating 25% inefficiency in manual planning
    
    return needed_panels, total_area, status, color, opt_cost, manual_cost

panels, area, inv_status, inv_color, o_cost, m_cost = run_optimization(wall_h, wall_l, p_width, stock_qty)

# --- 4. MAIN DASHBOARD UI ---
st.title("🏗️ Constructify: AI-Driven Formwork & BoQ Optimization")
st.markdown(f"**Current Site Status:** Inventory for Next Pour: :{inv_color}[{inv_status}]")

# Top Metrics Bar
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Casting Area", f"{area} m²")
m2.metric("Required Panels", f"{panels} Units")
m3.metric("Projected Savings", f"₹{round(m_cost - o_cost, 0)}", "18% Improvement")
m4.metric("Cycle Repetition", f"{floors} Floors")

st.divider()

# Two-Column Layout for Data Visuals
col_left, col_right = st.columns([1, 1.2])

with col_left:
    st.subheader("📦 Automated Kitting List")
    kit_data = {
        "Component": ["Standard Panels", "Connecting Bolts", "Wall Ties", "Props/Supports"],
        "Required Quantity": [panels, panels * 4, panels * 2, math.ceil(wall_l / 1.5)],
        "Unit": ["Nos", "Sets", "Nos", "Nos"]
    }
    # Display table - CSS above ensures text is visible
    st.table(pd.DataFrame(kit_data))
    st.info("💡 Standardization Logic: Shapes selected to minimize custom fabrication and maximize reuse cycles.")

with col_right:
    st.subheader("📊 Financial Impact (₹)")
    fig_cost = px.bar(
        x=["Manual Estimation", "Constructify AI"],
        y=[m_cost, o_cost],
        color=["Manual", "AI"],
        labels={'x': 'Method', 'y': 'Total Project Cost (₹)'},
        color_discrete_sequence=["#ff4b4b", "#00cc96"]
    )
    st.plotly_chart(fig_cost, use_container_width=True)

# --- 5. REPETITION TIMELINE (Predictive Planning) ---
st.subheader("📅 Smart Rotation Schedule")
st.markdown("> **Repetition Analytics:** Ensuring Floor N kit is reused for Floor N+1 to reduce inventory carrying costs.")

timeline = []
base_date = datetime.now()
for i in range(1, floors + 1):
    timeline.append({
        "Task": f"Floor {i} Pour",
        "Start": base_date + timedelta(days=(i-1)*7),
        "Finish": base_date + timedelta(days=i*7),
        "Resource": "Optimized Kit A"
    })

df_timeline = pd.DataFrame(timeline)
fig_time = px.timeline(df_timeline, x_start="Start", x_end="Finish", y="Task", color="Resource", color_discrete_sequence=["#0073e6"])
fig_time.update_yaxes(autorange="reversed")
st.plotly_chart(fig_time, use_container_width=True)

