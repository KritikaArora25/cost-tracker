# 💰 Snowflake Cost Tracker

A full-stack analytics application built using **FastAPI, Streamlit, Snowflake, SQLAlchemy, and Pandas** to monitor Snowflake query costs, warehouse utilization, user activity, and overall cloud data warehouse spending.

---

## 📌 Overview

Snowflake Cost Tracker provides a centralized dashboard for analyzing Snowflake usage and identifying cost optimization opportunities.

The application enables users to:

- Monitor Snowflake query costs
- Track warehouse consumption
- Analyze user activity
- Identify expensive and slow-running queries
- Monitor table-level resource usage
- Review execution performance metrics

---

## 🚀 Features

### 📊 Dashboard
- Total Cost Overview
- Total Credits Consumed
- Total Queries Executed
- Average Query Execution Time

### 🔍 Query Analysis
- Top Expensive Queries
- Slowest Queries
- High Cost & High Execution Time Queries
- Query Cost Visualization

### 🏢 Warehouse Analysis
- Warehouse-wise Cost Analysis
- Credit Consumption Tracking
- Query Volume Monitoring
- Download Warehouse Reports

### 👤 User Analysis
- User-wise Cost Distribution
- Query Activity Monitoring
- Execution Performance Insights

### 📋 Table Analysis
- Table Cost Distribution
- Query Usage Trends
- Resource Consumption Analysis

### 🎯 Interactive Filters
- Filter by User
- Filter by Warehouse
- Dynamic Dashboard Updates

---

## 🛠️ Technology Stack

### Frontend
- Streamlit

### Backend
- FastAPI
- Uvicorn

### Database
- Snowflake

### Data Processing
- Pandas

### Database Connectivity
- SQLAlchemy
- Snowflake SQLAlchemy

---

## 📂 Project Structure

```text
cost_tracker/
│
├── app.py                # FastAPI backend APIs
├── streamlit_app.py      # Streamlit dashboard
├── requirements.txt
├── README.md
└── .gitignore