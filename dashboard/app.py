import streamlit as st
import pandas as pd
from pathlib import Path

from config import PROCESSED_DATA_DIR

DATA_PATH = PROCESSED_DATA_DIR / "fact_service_prices.csv"

st.set_page_config(page_title="Nepal Healthcare Price Transparency", layout="wide")
st.title("Nepal Healthcare Price Transparency Dashboard")

if not DATA_PATH.exists():
    st.error("Processed data not found. Run the ETL pipeline first.")
    st.stop()

pricing = pd.read_csv(DATA_PATH)
pricing["date"] = pd.to_datetime(pricing["date"], errors="coerce")

locations = sorted(pricing["location"].dropna().unique())
categories = sorted(pricing["category"].dropna().unique())
hospitals = sorted(pricing["hospital_name"].dropna().unique())
services = sorted(pricing["service_name"].dropna().unique())

with st.sidebar:
    st.header("Filters")
    selected_locations = st.multiselect("Location", locations, default=locations)
    selected_categories = st.multiselect("Category", categories, default=categories)
    selected_hospitals = st.multiselect("Hospital", hospitals, default=hospitals)
    selected_service = st.selectbox("Service", ["All"] + services)

filtered = pricing[
    pricing["location"].isin(selected_locations)
    & pricing["category"].isin(selected_categories)
    & pricing["hospital_name"].isin(selected_hospitals)
]

if selected_service != "All":
    filtered = filtered[filtered["service_name"] == selected_service]

st.subheader("Price Comparison")
st.write("Compare service prices across selected hospitals and categories.")

if filtered.empty:
    st.warning("No records match the selected filters.")
else:
    total_records = len(filtered)
    lowest_price = int(filtered["price_npr"].min())
    highest_price = int(filtered["price_npr"].max())
    average_price = round(filtered["price_npr"].mean(), 2)

    st.markdown("### Filter Summary")
    c1, c2, c3 = st.columns(3)
    c1.metric("Total records", total_records)
    c2.metric("Lowest price", f"NPR {lowest_price}")
    c3.metric("Average price", f"NPR {average_price}")

    st.dataframe(filtered.sort_values(["hospital_name", "service_name", "price_npr"]))

    st.subheader("Cheapest Hospitals by Service")
    cheapest = (
        filtered.loc[filtered.groupby("service_name")["price_npr"].idxmin()]
        .sort_values(["category", "service_name", "price_npr"])
    )
    st.table(cheapest[["service_name", "hospital_name", "price_npr", "location", "category"]].head(10))

    st.subheader("Average Price by Category")
    avg_by_category = filtered.groupby("category")["price_npr"].mean().round(2).reset_index()
    st.bar_chart(avg_by_category.rename(columns={"category": "index"}).set_index("index"))

    st.subheader("Average Price by Service")
    avg_by_service = filtered.groupby("service_name")["price_npr"].mean().round(2).reset_index().sort_values("price_npr")
    st.bar_chart(avg_by_service.rename(columns={"service_name": "index"}).set_index("index"))

    if filtered["date"].notna().any():
        st.subheader("Price Trend Over Time")
        trend = filtered.groupby("date")["price_npr"].mean().round(2).reset_index()
        st.line_chart(trend.rename(columns={"date": "index"}).set_index("index"))
