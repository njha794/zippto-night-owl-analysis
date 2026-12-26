import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Zippto Night Owl Dashboard", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("Data/clean/dashboard_summary.csv")
    rep = pd.read_csv("Data/clean/dashboard_repeat.csv")
    stores = pd.read_csv("Data/clean/stores_clean.csv")
    return df, rep, stores

df, rep, stores = load_data()

st.title("🦉 Zippto Night Owl: Unit Economics & Experiment Dashboard")
st.markdown("Interactive analysis of post-launch performance, unit economics, and the Free-Delivery A/B test.")

# --- SIDEBAR FILTERS ---
st.sidebar.header("Filters")
period = st.sidebar.radio("Time Period", ["Post-Launch (Weeks 9-16)", "All 16 Weeks", "Pre-Launch (Weeks 1-8)"])

if period == "Post-Launch (Weeks 9-16)":
    dff = df[df["is_since_launch"] == True].copy()
    rff = rep[rep["is_since_launch"] == True].copy()
elif period == "Pre-Launch (Weeks 1-8)":
    dff = df[df["is_since_launch"] == False].copy()
    rff = rep[rep["is_since_launch"] == False].copy()
else:
    dff = df.copy()
    rff = rep.copy()

cities = st.sidebar.multiselect("City", sorted(dff["city"].unique()), default=sorted(dff["city"].unique()))
hour_bands = st.sidebar.multiselect("Hour Band", sorted(dff["hour_band"].unique()), default=sorted(dff["hour_band"].unique()))
weeks = st.sidebar.multiselect("Week Number", sorted(dff["week_num"].unique()), default=sorted(dff["week_num"].unique()))
exp_groups = st.sidebar.multiselect("Experiment Group", sorted(dff["experiment_group"].dropna().unique()), default=sorted(dff["experiment_group"].dropna().unique()))

dff = dff[(dff["city"].isin(cities)) & (dff["hour_band"].isin(hour_bands)) & (dff["week_num"].isin(weeks)) & (dff["experiment_group"].isin(exp_groups))]
rff = rff[(rff["city"].isin(cities)) & (rff["hour_band"].isin(hour_bands)) & (rff["week_num"].isin(weeks)) & (rff["experiment_group"].isin(exp_groups))]

# --- FIXED NIGHT STORE COST ---
night_selected = "00:00-04:00 (Night)" in hour_bands
post_weeks_selected = len([w for w in weeks if w >= 9])
night_stores_count = stores[(stores["night_enabled"] == True) & (stores["city"].isin(cities))]["store_id"].nunique()
fixed_store_cost = (night_stores_count * (post_weeks_selected * 7) * 2300.0) if (night_selected and post_weeks_selected > 0) else 0.0

# --- TOP KPIS ---
tot_orders = dff["orders"].sum()
tot_net_gmv = dff["net_gmv"].sum()
aov = (dff["gross_gmv"].sum() / tot_orders) if tot_orders > 0 else 0
tot_cm = dff["cm_before_store"].sum() - fixed_store_cost
cm_per_order = (tot_cm / tot_orders) if tot_orders > 0 else 0
ontime_pct = (dff["on_time_orders"].sum() / tot_orders * 100) if tot_orders > 0 else 0
rep_rate = (rff["repeat_customers"].sum() / rff["unique_customers"].sum() * 100) if rff["unique_customers"].sum() > 0 else 0

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Delivered Orders", f"{tot_orders:,}")
c2.metric("Net GMV", f"₹{tot_net_gmv:,.0f}")
c3.metric("Gross AOV", f"₹{aov:,.2f}")
c4.metric("Net Margin / Order", f"₹{cm_per_order:,.2f}")
c5.metric("Repeat Rate", f"{rep_rate:.1f}%")
c6.metric("On-Time %", f"{ontime_pct:.1f}%")

st.divider()

col1, col2 = st.columns(2)
with col1:
    st.subheader("Weekly Orders Trend (Day vs Night)")
    w_trend = dff.groupby(["week_num", "day_part"])["orders"].sum().reset_index()
    st.plotly_chart(px.line(w_trend, x="week_num", y="order_id" if "order_id" in w_trend else "orders", color="day_part", markers=True), use_container_width=True)

with col2:
    st.subheader("City Drill-Down: Avg Margin Before Store Cost")
    c_trend = dff.groupby(["city", "day_part"]).agg(orders=("orders", "sum"), cm=("cm_before_store", "sum")).reset_index()
    c_trend["Avg_CM"] = c_trend["cm"] / c_trend["orders"]
    st.plotly_chart(px.bar(c_trend, x="city", y="Avg_CM", color="day_part", barmode="group"), use_container_width=True)

col3, col4 = st.columns(2)
with col3:
    st.subheader("Hour Band Unit Economics")
    hb = dff.groupby("hour_band").agg(orders=("orders", "sum"), cm=("cm_before_store", "sum")).reset_index()
    hb["Avg_CM"] = hb["cm"] / hb["orders"]
    st.plotly_chart(px.bar(hb, x="hour_band", y="Avg_CM", color="hour_band", text_auto=".1f"), use_container_width=True)

with col4:
    st.subheader("A/B Test: Weekly Orders by Experiment Group")
    ab = dff[dff["is_since_launch"] == True].groupby(["week_num", "experiment_group"])["orders"].sum().reset_index()
    st.plotly_chart(px.line(ab, x="week_num", y="orders", color="experiment_group", markers=True), use_container_width=True)

st.subheader("City × Hour Band Drill-Down Table")
drill = dff.groupby(["city", "hour_band"]).agg(
    Orders=("orders", "sum"),
    Net_GMV=("net_gmv", "sum"),
    CM_Before_Store=("cm_before_store", "sum"),
    On_Time_Orders=("on_time_orders", "sum")
).reset_index()
drill["Avg_CM_Before_Store"] = (drill["CM_Before_Store"] / drill["Orders"]).round(2)
drill["On_Time_%"] = (drill["On_Time_Orders"] / drill["Orders"] * 100).round(2)
st.dataframe(drill[["city", "hour_band", "Orders", "Net_GMV", "Avg_CM_Before_Store", "On_Time_%"]], use_container_width=True)
