from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------- 1. Page setup ----------
st.set_page_config(page_title="Superstore Executive Dashboard", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "superstore.csv"  # relative path, no hardcoding


# ---------- 2. Load data (cached) ----------
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, encoding="latin1")
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y")
    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    return df


df = load_data()

st.title("📊 Superstore Executive Dashboard")
st.caption("Interactive sales & profit analysis, 2014-2017")

# ---------- 3. Sidebar filters ----------
st.sidebar.header("Filters")

regions = st.sidebar.multiselect("Region", sorted(df["Region"].unique()), default=sorted(df["Region"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))
segments = st.sidebar.multiselect("Segment", sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique()))

filtered = df[
    df["Region"].isin(regions) & df["Category"].isin(categories) & df["Segment"].isin(segments)
]

# Empty-state handling
if filtered.empty:
    st.warning("No data matches the selected filters. Please widen your selection.")
    st.stop()

# ---------- 4. KPI cards (with year-over-year deltas) ----------
def kpis(data: pd.DataFrame) -> dict:
    sales = data["Sales"].sum()
    profit = data["Profit"].sum()
    return {
        "sales": sales,
        "profit": profit,
        "margin": profit / sales * 100 if sales else 0,
        "orders": data["Order ID"].nunique(),
    }


latest_year = int(filtered["Year"].max())
cur = kpis(filtered[filtered["Year"] == latest_year])
prev_data = filtered[filtered["Year"] == latest_year - 1]
prev = kpis(prev_data) if not prev_data.empty else None
total = kpis(filtered)


def pct_delta(now, before):
    return f"{(now - before) / abs(before) * 100:+.1f}% vs {latest_year - 1}" if prev and before else None


st.subheader(f"Key metrics (all selected data) - delta compares {latest_year} vs {latest_year - 1}")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Sales", f"${total['sales']:,.0f}", pct_delta(cur["sales"], prev["sales"]) if prev else None)
c2.metric("Total Profit", f"${total['profit']:,.0f}", pct_delta(cur["profit"], prev["profit"]) if prev else None)
c3.metric(
    "Profit Margin",
    f"{total['margin']:.1f}%",
    f"{cur['margin'] - prev['margin']:+.1f} pts vs {latest_year - 1}" if prev else None,
)
c4.metric("Orders", f"{total['orders']:,}", pct_delta(cur["orders"], prev["orders"]) if prev else None)

st.divider()

# ---------- 5. Interactive Plotly charts ----------
# Chart 1: Trend
monthly = filtered.groupby("Month", as_index=False)[["Sales", "Profit"]].sum()
fig_trend = px.line(monthly, x="Month", y=["Sales", "Profit"], markers=True, title="Monthly Sales & Profit Trend")
fig_trend.update_layout(yaxis_title="USD", legend_title="")
st.plotly_chart(fig_trend, use_container_width=True)

left, right = st.columns(2)

# Chart 2: Comparison
sub = filtered.groupby(["Category", "Sub-Category"], as_index=False)["Profit"].sum().sort_values("Profit")
fig_bar = px.bar(
    sub, x="Profit", y="Sub-Category", color="Category", orientation="h", title="Profit by Sub-Category"
)
left.plotly_chart(fig_bar, use_container_width=True)

# Chart 3: Relationship
fig_scatter = px.scatter(
    filtered,
    x="Discount",
    y="Profit",
    color="Category",
    hover_data=["Product Name", "Sales"],
    opacity=0.5,
    title="Discount vs Profit",
)
right.plotly_chart(fig_scatter, use_container_width=True)

# ---------- 6. Automated insight ----------
best_month = monthly.loc[monthly["Sales"].idxmax()]
best_sub = sub.iloc[-1]
worst_sub = sub.iloc[0]
high_disc = filtered[filtered["Discount"] > 0.3]["Profit"].sum()

insight = (
    f"**Insight:** Sales peaked in **{best_month['Month']:%B %Y}** (${best_month['Sales']:,.0f}). "
    f"**{best_sub['Sub-Category']}** is the most profitable sub-category (${best_sub['Profit']:,.0f}), "
    f"while **{worst_sub['Sub-Category']}** has the lowest profit (${worst_sub['Profit']:,.0f}). "
)
if high_disc < 0:
    insight += f"Orders with discounts above 30% lost **${abs(high_disc):,.0f}** in total."

st.info(insight)

# ---------- 7. Download filtered data ----------
st.download_button(
    "⬇️ Download filtered data (CSV)",
    data=filtered.drop(columns=["Month"]).to_csv(index=False).encode("utf-8"),
    file_name="filtered_superstore.csv",
    mime="text/csv",
)
