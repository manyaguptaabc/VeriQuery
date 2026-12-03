
import streamlit as st
import requests
import pandas as pd

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="VeriQuery | Business Intelligence",
    page_icon="📊",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"


# --------------------------------------------------
# HELPER FUNCTION: FETCH DATA FROM BACKEND
# --------------------------------------------------

def fetch_data(endpoint):
    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            timeout=15
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        st.error(f"Unable to load data from {endpoint}: {error}")
        return None


# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("VeriQuery")
st.subheader("AI-Powered Business Intelligence Platform")

st.markdown(
    "Explore business performance, revenue trends, "
    "product categories, and customer behaviour."
)

st.divider()


# --------------------------------------------------
# BACKEND CONNECTION STATUS
# --------------------------------------------------

health = fetch_data("/health")

if health:
    st.success("Backend connected successfully!")
else:
    st.error(
        "Backend is not available. "
        "Please start the FastAPI server."
    )
    st.stop()


# --------------------------------------------------
# 1. BUSINESS OVERVIEW
# --------------------------------------------------

st.header("Business Overview")

overview = fetch_data("/analytics/overview")

if overview:
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        f"R$ {overview['total_revenue_brl']:,.2f}"
    )

    col2.metric(
        "Delivered Orders",
        f"{overview['delivered_orders']:,}"
    )

    col3.metric(
        "Unique Customers",
        f"{overview['unique_customers']:,}"
    )

    col4.metric(
        "Average Order Value",
        f"R$ {overview['average_order_value_brl']:,.2f}"
    )

st.divider()


# --------------------------------------------------
# 2. PRODUCT CATEGORY ANALYSIS
# --------------------------------------------------

st.header("Product Category Analysis")

categories = fetch_data("/analytics/categories")

if categories:
    category_df = pd.DataFrame(categories)

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Top 10 Categories by Revenue")

        st.bar_chart(
            category_df.set_index("category")["revenue_brl"],
            horizontal=True
        )

    with col2:
        st.subheader("Category Revenue Details")

        st.dataframe(
            category_df,
            use_container_width=True,
            hide_index=True
        )

st.divider()


# --------------------------------------------------
# 3. MONTHLY REVENUE ANALYSIS
# --------------------------------------------------

st.header("Monthly Revenue Trends")

monthly_data = fetch_data("/analytics/monthly-revenue")

if monthly_data:
    monthly_df = pd.DataFrame(monthly_data)

    st.subheader("Monthly Product Revenue")

    st.line_chart(
        monthly_df.set_index("month")["revenue_brl"]
    )

    st.subheader("Monthly Revenue Details")

    st.dataframe(
    monthly_df,
    width="stretch",
    hide_index=True
)

    

st.divider()


# --------------------------------------------------
# 4. CUSTOMER SEGMENTATION
# --------------------------------------------------

st.header("Customer Segmentation")

segments = fetch_data("/analytics/customer-segments")

if segments:
    segment_df = pd.DataFrame(segments)

    st.subheader("Customer Distribution by Segment")

    st.bar_chart(
        segment_df.set_index("segment")["total_customers"],
        horizontal=True
    )

    st.subheader("RFM Segment Details")

    st.dataframe(
    segment_df,
    width="stretch",
    hide_index=True
)
    

st.divider()


# --------------------------------------------------
# 5. REVENUE BY CUSTOMER SEGMENT
# --------------------------------------------------

st.header("Revenue by Customer Segment")

segment_revenue = fetch_data("/analytics/segment-revenue")

if segment_revenue:
    revenue_df = pd.DataFrame(segment_revenue)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Segment Revenue Comparison")

        st.bar_chart(
            revenue_df.set_index("segment")["revenue_brl"],
            horizontal=True
        )

    with col2:
        st.subheader("Revenue Details")

        st.dataframe(
    revenue_df,
    width="stretch",
    hide_index=True
)
        

st.divider()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.caption(
    "VeriQuery | AI-Powered Business Intelligence Platform"
)
