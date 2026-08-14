import streamlit as st
from sqlalchemy import create_engine
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

engine = create_engine(os.getenv("SNOWFLAKE_URL"))

    
query = """
SELECT *
FROM V_QUERY_COST_DETAILS;
"""

df = pd.read_sql(query, engine)


st.set_page_config(
    page_title="Snowflake Cost Tracker",
    page_icon="💰",
    layout="wide"
)



st.sidebar.title("💰 Cost Tracker")

page = st.sidebar.radio(
    "Navigate",
    [
        "Dashboard",
        "Queries",
        "Warehouses",
        "Users",
        "Tables"
    ]
)

st.sidebar.subheader("🔎 Filters")
        
col1, col2 = st.columns(2)

with col1:
    selected_user = st.sidebar.selectbox(
        "Select User",
        ["All"] + sorted(df["username"].dropna().unique().tolist())
    )

with col2:
    selected_warehouse = st.sidebar.selectbox(
        "Select Warehouse",
        ["All"] + sorted(df["warehouse_name"].dropna().unique().tolist())
    )

filtered_df = df.copy()

if selected_user != "All":
    filtered_df = filtered_df[
        filtered_df["username"] == selected_user
    ]

if selected_warehouse != "All":
    filtered_df = filtered_df[
        filtered_df["warehouse_name"] == selected_warehouse
    ]

st.sidebar.markdown("---")
 
st.sidebar.info("""
### Snowflake Cost Tracker
 
This dashboard helps analyze:
 
- 💰 Query Cost
- 🏢 Warehouse Usage
- 👤 User Activity
- 📋 Table Cost
- ⏱️ Query Performance
""")




if page == 'Dashboard':
    st.title("💰 Snowflake Cost & Expense Tracker")
    st.write("Monitor query costs, warehouse usage, table costs, and query performance.")
    
    
    st.subheader("📊 Cost Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    col1.metric("💰 Total Cost", f"${df['cost'].sum():,.2f}")
    col2.metric("⚡ Total Credits", f"{df['credits_used'].sum():,.2f}")
    col3.metric("⏱️ Avg Execution Time", f"{df['execution_time'].mean():,.2f}")
    col4.metric("🔢 Total Queries", len(df))



if page == "Queries":     
    st.title("🔎 Query Analysis")     
    st.caption("Identify expensive, slow, and potentially inefficient queries.")

    

    st.subheader("🔥 Top 5 Most Expensive Queries")
    
    expensive_queries = (
        filtered_df[
            [
                "query_id",
                "username",
                "warehouse_name",
                "table_name",
                "cost",
                "credits_used",
                "execution_time"
            ]
        ]
        .sort_values("cost", ascending=False)
        .head(5)
    )
    
    st.dataframe(expensive_queries, hide_index=True, use_container_width=True)

    st.subheader("🔥 Top 5 Queries by Cost")
        
    query_chart = (
        filtered_df[["query_id", "cost"]]
        .sort_values("cost", ascending=False)
        .head(5)
        .set_index("query_id")
    )
    
    st.bar_chart(query_chart)

    st.subheader("⏱️ Slowest Queries")
        
    slow_queries = (
        filtered_df[
            ["query_id", "username", "warehouse_name",
            "table_name", "execution_time"]
        ]
        .sort_values("execution_time", ascending=False)
        .head(5)
    )
    
    st.dataframe(slow_queries)
    
    st.bar_chart(
        slow_queries.set_index("query_id")["execution_time"]
    )

    st.subheader("🔥 High Cost & Slow Queries")
        
    cost_slow_queries = (
        filtered_df[
            ["query_id", "username", "warehouse_name",
            "table_name", "cost", "execution_time"]
        ]
        .sort_values(
            ["cost", "execution_time"],
            ascending=[False, False]
        )
        .head(5)
    )
    
    st.dataframe(cost_slow_queries, hide_index=True, use_container_width=True)

if page == "Warehouses":
 
    st.title("🏢 Warehouse Analysis")
 
    st.caption(
        "Analyze warehouse cost, credit consumption, and query performance."
    )
 
    warehouse_usage = (
        filtered_df.groupby("warehouse_name")
        .agg(
            total_cost=("cost", "sum"),
            total_credits=("credits_used", "sum"),
            total_queries=("query_id", "count"),
            avg_execution_time=("execution_time", "mean")
        )
        .reset_index()
        .sort_values("total_cost", ascending=False)
    )
 
    warehouse_usage["avg_execution_time"] = (
        warehouse_usage["avg_execution_time"].round(2)
    )
 
    st.subheader("🏢 Warehouse Usage Summary")
 
    st.dataframe(
        warehouse_usage,
        hide_index=True,
        use_container_width=True
    )
 
    st.subheader("💰 Cost by Warehouse")
 
    st.bar_chart(
        warehouse_usage.set_index("warehouse_name")["total_cost"]
    )

    csv = warehouse_usage.to_csv(index=False)
 
    st.download_button(
        "⬇ Download Warehouse Report",
        csv,
        "warehouse_report.csv",
        "text/csv"
    )

if page == "Users":
 
    st.title("👤 User Cost Analysis")
 
    st.caption(

        "Analyze user-level Snowflake cost and query activity."

    )
 
    user_usage = (

        filtered_df.groupby("username")

        .agg(

            total_cost=("cost", "sum"),

            total_credits=("credits_used", "sum"),

            total_queries=("query_id", "count"),

            avg_execution_time=("execution_time", "mean")

        )

        .reset_index()

        .sort_values("total_cost", ascending=False)

    )
 
    user_usage["avg_execution_time"] = (

        user_usage["avg_execution_time"].round(2)

    )
 
    st.subheader("👤 User Usage Summary")
 
    st.dataframe(

        user_usage,
        hide_index=True,
        use_container_width=True

    )
 
    st.subheader("💰 Cost by User")
 
    st.bar_chart(

        user_usage.set_index("username")["total_cost"]

    )
 
if page == "Tables":
 
    st.title("📋 Table Cost Analysis")
 
    st.caption(

        "Analyze which tables are contributing most to Snowflake cost."

    )
 
    table_usage = (

        filtered_df.groupby("table_name")

        .agg(

            total_cost=("cost", "sum"),

            total_credits=("credits_used", "sum"),

            total_queries=("query_id", "count"),

            avg_execution_time=("execution_time", "mean")

        )

        .reset_index()

        .sort_values("total_cost", ascending=False)

    )
 
    table_usage["avg_execution_time"] = (

        table_usage["avg_execution_time"].round(2)

    )
 
    st.subheader("📋 Table Usage Summary")
 
    st.dataframe(

        table_usage,
        hide_index=True,
        use_container_width=True

    )
 
    st.subheader("💰 Cost by Table")
 
    st.bar_chart(

        table_usage.set_index("table_name")["total_cost"]

    )
 