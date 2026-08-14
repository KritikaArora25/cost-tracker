from fastapi import FastAPI
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI(title="Snowflake Cost Tracker API")
 
 
# USE YOUR EXISTING WORKING SNOWFLAKE CONNECTION
engine = create_engine(os.getenv("SNOWFLAKE_URL"))
 
 
@app.get("/")
def home():
    return {
        "message": "Snowflake Cost Tracker API is running"
    }
 
 
@app.get("/api/queries/expensive")
def get_expensive_queries():
    query = text("""
        SELECT
            QUERY_ID,
            USERNAME,
            WAREHOUSE_NAME,
            WAREHOUSES_SIZE,
            TABLE_NAME,
            QUERY_TEXT,
            CREDITS_USED,
            COST,
            EXECUTION_TIME
        FROM COST_TRACKER_DB.COST_ANALYTICS.V_QUERY_COST_DETAILS
        ORDER BY COST DESC
        LIMIT 10
    """)
 
    with engine.connect() as connection:
        result = connection.execute(query)
        # Important: use mappings() with SQLAlchemy 2.x
        rows = result.mappings().all()
    return rows

@app.get("/api/users/cost")
def get_users_by_cost():
 
    query = text("""
        SELECT
            u.USERNAME,
            SUM(q.COST) AS TOTAL_COST
        FROM COST_TRACKER_DB.COST_ANALYTICS.QUERIES q
        JOIN COST_TRACKER_DB.COST_ANALYTICS.USERS u
            ON q.USER_ID = u.USER_ID
        GROUP BY u.USERNAME
        ORDER BY TOTAL_COST DESC
        LIMIT 10
    """)
 
    try:
        with engine.connect() as connection:
            result = connection.execute(query)
            rows = result.mappings().all()
 
        return rows
 
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/warehouses/cost")

def get_warehouses_by_cost(): 
    query = text("""
        SELECT
            w.WAREHOUSE_NAME,
            SUM(q.COST) AS TOTAL_COST
        FROM COST_TRACKER_DB.COST_ANALYTICS.QUERIES q
        JOIN COST_TRACKER_DB.COST_ANALYTICS.WAREHOUSES w
            ON q.WAREHOUSE_ID = w.WAREHOUSE_ID
        GROUP BY w.WAREHOUSE_NAME
        ORDER BY TOTAL_COST DESC
        LIMIT 10

    """)
 
    try:
        with engine.connect() as connection:
            result = connection.execute(query)
            rows = result.mappings().all()
        return rows
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/tables/cost")
def get_tables_by_cost(): 
    query = text("""
        SELECT
            TABLE_NAME,
            SUM(COST) AS TOTAL_COST
        FROM COST_TRACKER_DB.COST_ANALYTICS.QUERIES
        GROUP BY TABLE_NAME
        ORDER BY TOTAL_COST DESC
        LIMIT 10
    """) 
    try:
        with engine.connect() as connection:
            result = connection.execute(query)
            rows = result.mappings().all()
        return rows 
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/cost/total")
def get_total_cost():
    query = text("""
        SELECT
            SUM(COST) AS TOTAL_COST
        FROM COST_TRACKER_DB.COST_ANALYTICS.EXPENSES
    """)
    try:
        with engine.connect() as connection:
            result = connection.execute(query)
            row = result.mappings().first()
        return row 
    except Exception as e:
        return {"error": str(e)} 

@app.get("/api/cost/daily")
def get_daily_cost():
    query = text("""
        SELECT
            EXPENSE_DATE,
            SUM(COST) AS TOTAL_COST
        FROM COST_TRACKER_DB.COST_ANALYTICS.EXPENSES
        GROUP BY EXPENSE_DATE
        ORDER BY EXPENSE_DATE
    """) 
    try:
        with engine.connect() as connection:
            result = connection.execute(query)
            rows = result.mappings().all() 
        return rows 
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/dashboard/summary")
def get_dashboard_summary(): 
    query = text("""
        SELECT
            SUM(COST) AS TOTAL_COST,
            SUM(CREDITS_USED) AS TOTAL_CREDITS,
            COUNT(*) AS TOTAL_QUERIES,
            AVG(EXECUTION_TIME) AS AVG_EXECUTION_TIME
        FROM COST_TRACKER_DB.COST_ANALYTICS.QUERIES
    """)
    try:
        with engine.connect() as connection:
            result = connection.execute(query)
            row = result.mappings().first()
        return row
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/queries/filter")
def filter_queries(
    username: str = None,
    warehouse: str = None
):
    query = text("""
        SELECT
            QUERY_ID,
            USERNAME,
            WAREHOUSE_NAME,
            WAREHOUSES_SIZE,
            TABLE_NAME,
            QUERY_TEXT,
            CREDITS_USED,
            COST,
            EXECUTION_TIME
        FROM COST_TRACKER_DB.COST_ANALYTICS.V_QUERY_COST_DETAILS
        WHERE (:username IS NULL OR USERNAME = :username)
          AND (:warehouse IS NULL OR WAREHOUSE_NAME = :warehouse)
        ORDER BY COST DESC
    """)
    try:
        with engine.connect() as connection:
            result = connection.execute(
                query,
                {
                    "username": username,
                    "warehouse": warehouse
                }
            )
            rows = result.mappings().all()
        return rows
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/users")
def get_users():
    query = text("""
        SELECT
            USER_ID,
            USERNAME,
            EMAIL
        FROM COST_TRACKER_DB.COST_ANALYTICS.USERS
        ORDER BY USERNAME
    """)
    try:
        with engine.connect() as connection:
            result = connection.execute(query)
            rows = result.mappings().all()
        return rows
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/warehouses")
def get_warehouses():
 
    query = text("""
        SELECT
            WAREHOUSE_ID,
            WAREHOUSE_NAME,
            WAREHOUSES_SIZE
        FROM COST_TRACKER_DB.COST_ANALYTICS.WAREHOUSES
        ORDER BY WAREHOUSE_NAME
    """)
 
    try:
        with engine.connect() as connection:
            result = connection.execute(query)
            rows = result.mappings().all()
 
        return rows
 
    except Exception as e:
        return {"error": str(e)}



@app.get("/api/dashboard/filtered-summary")
def get_filtered_summary(
    username: str = None,
    warehouse: str = None
):
    query = text("""
        SELECT
            SUM(COST) AS TOTAL_COST,
            SUM(CREDITS_USED) AS TOTAL_CREDITS,
            COUNT(*) AS TOTAL_QUERIES,
            AVG(EXECUTION_TIME) AS AVG_EXECUTION_TIME
        FROM COST_TRACKER_DB.COST_ANALYTICS.V_QUERY_COST_DETAILS
        WHERE (:username IS NULL OR USERNAME = :username)
          AND (:warehouse IS NULL OR WAREHOUSE_NAME = :warehouse)
    """)
    try:
        with engine.connect() as connection:
            result = connection.execute(
                query,
                {
                    "username": username,
                    "warehouse": warehouse
                }
            )
            row = result.mappings().first()
        return row
    except Exception as e:
        return {"error": str(e)}
 