import pandas as pd
import sqlite3
import streamlit as st
import plotly.express as px

conn = sqlite3.connect("retail_sales_warehouse.db")
query = "SELECT * FROM retail_sales"
df = pd.read_sql(query, conn)
df.columns = df.columns.str.strip()

if "Date" in df.columns:
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

st.set_page_config(page_title="Retail Sales Dashboard", layout="wide")

theme = st.radio("Select Theme:", ["Light", "Dark"], index=0, horizontal=True)
template = "plotly_dark" if theme == "Dark" else "plotly_white"

st.title("📊 Retail Sales Dashboard")
st.markdown("An interactive dashboard for analyzing retail sales data stored in SQL warehouse.")

st.subheader("Key Performance Indicators")

if "Total Amount" in df.columns and "Quantity" in df.columns:
    total_sales = df["Total Amount"].sum()
    avg_sales = df["Total Amount"].mean()
    total_quantity = df["Quantity"].sum()
else:
    st.error("Required columns not found in dataset.")
    st.stop()

total_transactions = len(df)

col1, col2, col3, col4 = st.columns(4)
col1.metric("💰 Total Sales", f"${total_sales:,.2f}")
col2.metric("📈 Average Sales", f"${avg_sales:,.2f}")
col3.metric("🛒 Total Transactions", total_transactions)
col4.metric("📦 Total Items Sold", f"{total_quantity:,}")

st.subheader("📅 Sales Trend Over Time")

if "Date" in df.columns:
    # Date filter below chart heading
    min_date, max_date = df["Date"].min(), df["Date"].max()
    start_date, end_date = st.date_input(
        "Select Date Range:",
        value=[min_date, max_date],
        min_value=min_date,
        max_value=max_date
    )

    filtered_trend = df[(df["Date"] >= pd.to_datetime(start_date)) & (df["Date"] <= pd.to_datetime(end_date))]

    monthly_sales = (
        filtered_trend.groupby(filtered_trend["Date"].dt.to_period("M"))["Total Amount"].sum().reset_index()
    )
    monthly_sales["Date"] = monthly_sales["Date"].astype(str)

    fig_trend = px.line(
        monthly_sales, x="Date", y="Total Amount", markers=True,
        title="Monthly Sales Trend", template=template
    )
    st.plotly_chart(fig_trend, use_container_width=True)

st.subheader("🏆 Top Product Categories")

if "Product Category" in df.columns:
    products = df["Product Category"].unique()
    selected_products = st.multiselect(
        "Filter by Product Category:", products, default=list(products)
    )
    filtered_products = df[df["Product Category"].isin(selected_products)]
else:
    st.error("'Product Category' column not found in your dataset.")
    st.stop()

top_products = (
    filtered_products.groupby("Product Category")["Total Amount"]
    .sum()
    .reset_index()
    .sort_values("Total Amount", ascending=False)
)

category_colors = {}
default_colors = ["#AA74A0", "#CEB5D4", "#D5CCAB"]

for i, cat in enumerate(top_products["Product Category"].unique()):
    category_colors[cat] = default_colors[i % len(default_colors)]

fig_products = px.bar(
    top_products, x="Product Category", y="Total Amount",
    title="Top Categories by Sales", text_auto=True,
    color="Product Category", color_discrete_map=category_colors,
    template=template
)
st.plotly_chart(fig_products, use_container_width=True)

st.subheader("📊 Sales Distribution by Category")

fig_pie = px.pie(
    top_products,
    names="Product Category",
    values="Total Amount",
    title="Share of Sales by Product Category",
    color="Product Category", color_discrete_map=category_colors,
    template=template
)
st.plotly_chart(fig_pie, use_container_width=True)

st.subheader("👥 Customer Demographics")

if "Gender" in df.columns:
    genders = df["Gender"].unique()
    selected_genders = st.multiselect("Filter by Gender:", genders, default=list(genders))
    filtered_demo = df[df["Gender"].isin(selected_genders)]
else:
    filtered_demo = df

if "Gender" in filtered_demo.columns:
    gender_sales = filtered_demo.groupby("Gender")["Total Amount"].sum().reset_index()
    fig_gender = px.bar(
        gender_sales,
        x="Gender",
        y="Total Amount",
        title="Sales by Gender",
        text_auto=True,
        color="Gender",
        color_discrete_map={"Female": "pink", "Male": "lightblue"},
        template=template
    )
    st.plotly_chart(fig_gender, use_container_width=True)

if "Age" in filtered_demo.columns:
    age_bins = [0, 18, 25, 35, 50, 65, 100]
    age_labels = ["<18", "18-24", "25-34", "35-49", "50-64", "65+"]
    filtered_demo["Age Group"] = pd.cut(filtered_demo["Age"], bins=age_bins, labels=age_labels, right=False)

    age_groups = filtered_demo["Age Group"].unique()
    selected_age_groups = st.multiselect("Filter by Age Group:", age_labels, default=age_labels)

    filtered_demo_age = filtered_demo[filtered_demo["Age Group"].isin(selected_age_groups)]
    age_sales = filtered_demo_age.groupby("Age Group")["Total Amount"].sum().reset_index()

    age_colors = {
        "<18": "#FFB347",
        "18-24": "#5483B3",
        "25-34": "#C1E8FF",
        "35-49": "#035063",
        "50-64": "#223034",
        "65+": "#BBA6DD"
    }

    fig_age = px.bar(
        age_sales, x="Age Group", y="Total Amount",
        title="Sales by Age Group", text_auto=True,
        color="Age Group", color_discrete_map=age_colors,
        template=template
    )
    st.plotly_chart(fig_age, use_container_width=True)
    
fig = px.scatter(
    df,
    x="Age",
    y="Total Amount",
    color="Gender",
    title="Age vs Spending",
    size="Quantity",
    hover_data=["Customer ID"],
    color_discrete_map={
        "Female": "pink",
        "Male": "blue"
    }
)

st.plotly_chart(fig, use_container_width=True)



st.subheader("📂 Raw Data")
with st.expander("View Raw Data Table"):
    st.dataframe(df)