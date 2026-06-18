import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

# PAGE CONFIG
st.set_page_config(
    page_title="Employee Attendance System",
    page_icon="🏢",
    layout="wide"
)

# LOGIN SYSTEM
USERNAME = "admin"
PASSWORD = "admin123"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    st.title("🔐 Employee Attendance System")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        if username == USERNAME and password == PASSWORD:
            st.session_state.logged_in = True
            st.rerun()

        else:
            st.error("Invalid Username or Password")

    st.stop()

# SIDEBAR
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go To",
    [
        "Dashboard",
        "Analytics",
        "Employee Search",
        "Reports"
    ]
)

# DATABASE
conn = sqlite3.connect("access_logs.db")

df = pd.read_sql(
    "SELECT * FROM Employee_Access_Log",
    conn
)
df = df[["Employee_ID", "DateTime", "Department"]]
conn.close()

# DATA CLEANING
df = df[["Employee_ID", "DateTime", "Department"]]

df["DateTime"] = pd.to_datetime(df["DateTime"])

df["Date"] = df["DateTime"].dt.date

# ATTENDANCE SUMMARY
attendance = (
    df.groupby(["Employee_ID", "Date"])
      .agg(
          Login_Time=("DateTime", "min"),
          Logout_Time=("DateTime", "max")
      )
      .reset_index()
)

attendance["Hours_Worked"] = (
    attendance["Logout_Time"] -
    attendance["Login_Time"]
).dt.total_seconds() / 3600

attendance["Hours_Worked"] = attendance["Hours_Worked"].round(2)
# Department Filter
selected_department = st.sidebar.selectbox(
    "Department Filter",
    ["All"] + sorted(df["Department"].unique().tolist())
)

if selected_department != "All":
    df = df[df["Department"] == selected_department]

# DASHBOARD PAGE
if page == "Dashboard":

    st.title("🏢 Employee Attendance & Access Monitoring System")

    selected_date = st.date_input(
        "Select Date",
        attendance["Date"].max()
    )

    daily_attendance = attendance[
        attendance["Date"] == selected_date
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Employees",
        df["Employee_ID"].nunique()
    )

    col2.metric(
        "Total Records",
        len(df)
    )

    col3.metric(
        "Employees Present",
        daily_attendance["Employee_ID"].nunique()
    )

    st.subheader("Attendance Summary")

    st.dataframe(
        daily_attendance,
        use_container_width=True
    )

# ANALYTICS PAGE
elif page == "Analytics":

    st.title("📊 Analytics Dashboard")

    daily_trend = (
        attendance.groupby("Date")
        .size()
        .reset_index(name="Employees")
    )

    fig1 = px.line(
        daily_trend,
        x="Date",
        y="Employees",
        title="Daily Attendance Trend"
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    dept_data = (
        df.groupby("Department")["Employee_ID"]
        .nunique()
        .reset_index()
    )

    fig2 = px.pie(
        dept_data,
        names="Department",
        values="Employee_ID",
        title="Department Distribution"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

    st.subheader("🏆 Top Employees")

    top_emp = (
        attendance.groupby("Employee_ID")
        .size()
        .reset_index(name="Days_Present")
        .sort_values(
            "Days_Present",
            ascending=False
        )
        .head(10)
    )
# EMPLOYEE SEARCH PAGE
elif page == "Employee Search":

    st.title("🔍 Employee Search")

    employee = st.selectbox(
        "Select Employee ID",
        sorted(df["Employee_ID"].unique())
    )

    emp_data = attendance[
        attendance["Employee_ID"] == employee
    ]

    dept_data = df[
        df["Employee_ID"] == employee
    ]

    if len(dept_data) > 0:
        dept = dept_data["Department"].iloc[0]
    else:
        dept = "Not Found"

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Days Present",
        len(emp_data)
    )

    col2.metric(
        "Department",
        dept
    )

    col3.metric(
        "Average Hours Worked",
        round(
            emp_data["Hours_Worked"].mean(),
            2
        )
    )

    st.subheader("Attendance Details")

    st.dataframe(
        emp_data,
        use_container_width=True
    )

# REPORTS PAGE
elif page == "Reports":

    st.title("📋 Reports")

    selected_date = st.date_input(
        "Select Report Date",
        attendance["Date"].max(),
        key="report_date"
    )

    present = attendance[
        attendance["Date"] == selected_date
    ]

    st.metric(
        "Employees Present",
        present["Employee_ID"].nunique()
    )

    st.dataframe(
        present,
        use_container_width=True
    )

    csv = attendance.to_csv(index=False)

    st.download_button(
        label="📥 Download Attendance Report",
        data=csv,
        file_name="attendance_report.csv",
        mime="text/csv"
    )