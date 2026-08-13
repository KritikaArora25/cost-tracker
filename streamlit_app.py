import streamlit as st
import requests
import pandas as pd
 
 
# =========================================================
# CONFIGURATION
# =========================================================
 
API_URL = "http://127.0.0.1:8000"
 
 
st.set_page_config(
    page_title="Snowflake Cost Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)
 
 
# =========================================================
# CUSTOM CSS
# =========================================================
 
st.markdown("""
<style>
 
    /* Main background */
    .stApp {
        background-color: #0e1117;
    }
 
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #262730;
    }
 
    /* Main content */
    .main {
        padding-top: 2rem;
    }
 
    /* KPI cards */
    div[data-testid="stMetric"] {
        background-color: #151820;
        border: 1px solid #292d36;
        padding: 18px;
        border-radius: 12px;
    }
 
    div[data-testid="stMetricLabel"] {
        font-size: 14px;
    }
 
    div[data-testid="stMetricValue"] {
        font-size: 30px;
    }
 
    /* Tables */
    div[data-testid="stDataFrame"] {
        border-radius: 10px;
    }
 
    /* Sidebar title */
    .sidebar-title {
        font-size: 24px;
        font-weight: 700;
        margin-bottom: 20px;
    }
 
    /* Section title */
    .page-subtitle {
        color: #9da3ae;
        font-size: 15px;
        margin-top: -10px;
        margin-bottom: 30px;
    }
 
</style>
""", unsafe_allow_html=True)
 
 
# =========================================================
# HELPER FUNCTIONS
# =========================================================
 
def get_api(endpoint, params=None):
 
    response = requests.get(
        f"{API_URL}{endpoint}",
        params=params,
        timeout=30
    )
 
    response.raise_for_status()
 
    return response.json()
 
 
def safe_number(value, default=0):
 
    if value is None:
        return default
 
    return value
 
 
# =========================================================
# SIDEBAR
# =========================================================
 
with st.sidebar:
 
    st.markdown(
        '<div class="sidebar-title">💰 Cost Tracker</div>',
        unsafe_allow_html=True
    )
 
    st.markdown("### Navigate")
 
    page = st.radio(
        "",
        [
            "Dashboard",
            "Queries",
            "Warehouses",
            "Users",
            "Tables"
        ],
        label_visibility="collapsed"
    )
 
    st.markdown("---")
 
    st.markdown("### 🔎 Filters")
 
 
    # -----------------------------------------------------
    # USERS
    # -----------------------------------------------------
 
    try:
 
        users = get_api("/api/users")
 
        user_names = ["All"]
 
        for user in users:
            user_names.append(
                user["username"]
            )
 
    except Exception:
 
        user_names = ["All"]
 
 
    selected_user = st.selectbox(
        "Select User",
        user_names
    )
 
 
    # -----------------------------------------------------
    # WAREHOUSES
    # -----------------------------------------------------
 
    try:
 
        warehouses = get_api("/api/warehouses")
 
        warehouse_names = ["All"]
 
        for warehouse in warehouses:
            warehouse_names.append(
                warehouse["warehouse_name"]
            )
 
    except Exception:
 
        warehouse_names = ["All"]
 
 
    selected_warehouse = st.selectbox(
        "Select Warehouse",
        warehouse_names
    )
 
 
# =========================================================
# COMMON FILTER PARAMETERS
# =========================================================
 
params = {}
 
if selected_user != "All":
    params["username"] = selected_user
 
if selected_warehouse != "All":
    params["warehouse"] = selected_warehouse
 
 
# =========================================================
# DASHBOARD PAGE
# =========================================================
 
if page == "Dashboard":
 
    st.title("💰 Snowflake Cost & Expense Tracker")
 
    st.markdown(
        '<div class="page-subtitle">'
        'Monitor query costs, warehouse usage, table costs, and query performance.'
        '</div>',
        unsafe_allow_html=True
    )
 
 
    # -----------------------------------------------------
    # SUMMARY
    # -----------------------------------------------------
 
    try:
 
        summary = get_api(
            "/api/dashboard/filtered-summary",
            params=params
        )
 
    except Exception as e:
 
        st.error(f"Unable to load dashboard summary: {e}")
        st.stop()
 
 
    st.header("📊 Cost Summary")
 
 
    col1, col2, col3, col4 = st.columns(4)
 
 
    with col1:
 
        st.metric(
            "💰 Total Cost",
            f"${safe_number(summary.get('total_cost')):,.2f}"
        )
 
 
    with col2:
 
        st.metric(
            "⚡ Total Credits",
            f"{safe_number(summary.get('total_credits')):,.2f}"
        )
 
 
    with col3:
 
        st.metric(
            "⏱️ Avg Execution Time",
            f"{safe_number(summary.get('avg_execution_time')):,.2f}"
        )
 
 
    with col4:
 
        st.metric(
            "🔢 Total Queries",
            safe_number(summary.get("total_queries"))
        )
 
 
    st.divider()
 
 
    # -----------------------------------------------------
    # DAILY COST
    # -----------------------------------------------------
 
    st.header("📈 Daily Cost")
 
 
    try:
 
        daily_data = get_api(
            "/api/cost/daily"
        )
 
        daily_df = pd.DataFrame(daily_data)
 
        if not daily_df.empty:
 
            daily_df["expense_date"] = pd.to_datetime(
                daily_df["expense_date"]
            )
 
            daily_df = daily_df.sort_values(
                "expense_date"
            )
 
            daily_df = daily_df.set_index(
                "expense_date"
            )
 
            st.line_chart(
                daily_df["total_cost"],
                use_container_width=True
            )
 
        else:
 
            st.info("No daily cost data available.")
 
    except Exception as e:
 
        st.error(f"Unable to load daily cost: {e}")
 
 
    st.divider()
 
 
    # -----------------------------------------------------
    # USERS + WAREHOUSES
    # -----------------------------------------------------
 
    col1, col2 = st.columns(2)
 
 
    # -----------------------------------------------------
    # TOP USERS
    # -----------------------------------------------------
 
    with col1:
 
        st.subheader("👤 Top Users by Cost")
 
        try:
 
            users_cost = get_api(
                "/api/users/cost"
            )
 
            users_df = pd.DataFrame(
                users_cost
            )
 
            if not users_df.empty:
 
                users_df = users_df.sort_values(
                    "total_cost",
                    ascending=False
                )
 
                users_df = users_df.set_index(
                    "username"
                )
 
                st.bar_chart(
                    users_df["total_cost"]
                )
 
            else:
 
                st.info("No user cost data.")
 
        except Exception as e:
 
            st.error(str(e))
 
 
    # -----------------------------------------------------
    # TOP WAREHOUSES
    # -----------------------------------------------------
 
    with col2:
 
        st.subheader("🏢 Top Warehouses by Cost")
 
        try:
 
            warehouse_cost = get_api(
                "/api/warehouses/cost"
            )
 
            warehouse_df = pd.DataFrame(
                warehouse_cost
            )
 
            if not warehouse_df.empty:
 
                warehouse_df = warehouse_df.sort_values(
                    "total_cost",
                    ascending=False
                )
 
                warehouse_df = warehouse_df.set_index(
                    "warehouse_name"
                )
 
                st.bar_chart(
                    warehouse_df["total_cost"]
                )
 
            else:
 
                st.info("No warehouse cost data.")
 
        except Exception as e:
 
            st.error(str(e))
 
 
    st.divider()
 
 
    # -----------------------------------------------------
    # TOP TABLES
    # -----------------------------------------------------
 
    st.header("🗄️ Top Tables by Cost")
 
 
    try:
 
        tables_cost = get_api(
            "/api/tables/cost"
        )
 
        tables_df = pd.DataFrame(
            tables_cost
        )
 
        if not tables_df.empty:
 
            tables_df = tables_df.sort_values(
                "total_cost",
                ascending=False
            )
 
            tables_df = tables_df.set_index(
                "table_name"
            )
 
            st.bar_chart(
                tables_df["total_cost"]
            )
 
        else:
 
            st.info("No table cost data.")
 
    except Exception as e:
 
        st.error(str(e))
 
 
# =========================================================
# QUERY ANALYSIS PAGE
# =========================================================
 
elif page == "Queries":
 
    st.title("🔍 Query Analysis")
 
    st.markdown(
        '<div class="page-subtitle">'
        'Identify expensive, slow, and potentially inefficient queries.'
        '</div>',
        unsafe_allow_html=True
    )
 
 
    # -----------------------------------------------------
    # EXPENSIVE QUERIES
    # -----------------------------------------------------
 
    st.header("🔥 Top 5 Most Expensive Queries")
 
 
    try:
 
        expensive = get_api(
            "/api/queries/expensive"
        )
 
        expensive_df = pd.DataFrame(
            expensive
        )
 
        if not expensive_df.empty:
 
            expensive_df = expensive_df.head(5)
 
            display_columns = [
                "query_id",
                "username",
                "warehouse_name",
                "table_name",
                "cost",
                "credits_used",
                "execution_time"
            ]
 
            display_columns = [
                col
                for col in display_columns
                if col in expensive_df.columns
            ]
 
            st.dataframe(
                expensive_df[display_columns],
                use_container_width=True,
                hide_index=True
            )
 
        else:
 
            st.info("No expensive queries found.")
 
    except Exception as e:
 
        st.error(str(e))
 
 
    st.divider()
 
 
    # -----------------------------------------------------
    # FILTERED QUERY ANALYSIS
    # -----------------------------------------------------
 
    st.header("🔥 Query Details")
 
 
    try:
 
        filtered_queries = get_api(
            "/api/queries/filter",
            params=params
        )
 
        query_df = pd.DataFrame(
            filtered_queries
        )
 
        if not query_df.empty:
 
            st.dataframe(
                query_df,
                use_container_width=True,
                hide_index=True
            )
 
        else:
 
            st.info(
                "No queries found for the selected filters."
            )
 
    except Exception as e:
 
        st.error(str(e))
 
 
# =========================================================
# WAREHOUSE PAGE
# =========================================================
 
elif page == "Warehouses":
 
    st.title("🏢 Warehouse Analysis")
 
    st.markdown(
        '<div class="page-subtitle">'
        'Analyze warehouse usage and cost.'
        '</div>',
        unsafe_allow_html=True
    )
 
 
    try:
 
        warehouse_cost = get_api(
            "/api/warehouses/cost"
        )
 
        warehouse_df = pd.DataFrame(
            warehouse_cost
        )
 
        if not warehouse_df.empty:
 
            st.subheader(
                "Warehouse Cost"
            )
 
            st.bar_chart(
                warehouse_df.set_index(
                    "warehouse_name"
                )["total_cost"]
            )
 
            st.subheader(
                "Warehouse Details"
            )
 
            st.dataframe(
                warehouse_df,
                use_container_width=True,
                hide_index=True
            )
 
    except Exception as e:
 
        st.error(str(e))
 
 
# =========================================================
# USERS PAGE
# =========================================================
 
elif page == "Users":
 
    st.title("👤 User Analysis")
 
    st.markdown(
        '<div class="page-subtitle">'
        'Analyze Snowflake cost by user.'
        '</div>',
        unsafe_allow_html=True
    )
 
 
    try:
 
        users_cost = get_api(
            "/api/users/cost"
        )
 
        users_df = pd.DataFrame(
            users_cost
        )
 
        if not users_df.empty:
 
            st.subheader(
                "User Cost"
            )
 
            st.bar_chart(
                users_df.set_index(
                    "username"
                )["total_cost"]
            )
 
            st.subheader(
                "User Cost Details"
            )
 
            st.dataframe(
                users_df,
                use_container_width=True,
                hide_index=True
            )
 
    except Exception as e:
 
        st.error(str(e))
 
 
# =========================================================
# TABLES PAGE
# =========================================================
 
elif page == "Tables":
 
    st.title("🗄️ Table Analysis")
 
    st.markdown(
        '<div class="page-subtitle">'
        'Identify tables contributing most to Snowflake cost.'
        '</div>',
        unsafe_allow_html=True
    )
 
 
    try:
 
        tables_cost = get_api(
            "/api/tables/cost"
        )
 
        tables_df = pd.DataFrame(
            tables_cost
        )
 
        if not tables_df.empty:
 
            st.subheader(
                "Table Cost"
            )
 
            st.bar_chart(
                tables_df.set_index(
                    "table_name"
                )["total_cost"]
            )
 
            st.subheader(
                "Table Cost Details"
            )
 
            st.dataframe(
                tables_df,
                use_container_width=True,
                hide_index=True
            )
 
    except Exception as e:
 
        st.error(str(e))