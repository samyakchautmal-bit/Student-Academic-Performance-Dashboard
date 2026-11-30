import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

st.set_page_config(
    page_title="Academic Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

DATA_FILE = "students.csv"

# Create sample dataset if it does not exist
if not os.path.exists(DATA_FILE):
    data = {
        "Name": ["Om", "Piyush", "Yatin", "Anushka", "Rahul",
                 "Sneha", "Amit", "Riya", "Karan", "Neha"],
        "Roll": [101, 102, 103, 104, 105, 106, 107, 108, 109, 110],
        "Python": [85, 72, 90, 88, 65, 78, 92, 70, 60, 80],
        "Maths": [78, 65, 88, 92, 70, 75, 95, 68, 58, 82],
        "DSA": [90, 80, 85, 95, 68, 82, 89, 75, 62, 86],
        "Attendance": [92, 85, 78, 95, 65, 80, 98, 72, 60, 88]
    }
    pd.DataFrame(data).to_csv(DATA_FILE, index=False)


def calculate_grade(avg):
    if avg >= 90:
        return "A+"
    elif avg >= 80:
        return "A"
    elif avg >= 70:
        return "B"
    elif avg >= 60:
        return "C"
    elif avg >= 50:
        return "D"
    else:
        return "F"


def load_data():
    try:
        df = pd.read_csv(DATA_FILE)
        return df
    except Exception as e:
        st.error(f"Error loading dataset: {e}")
        return pd.DataFrame()


def clean_data(df):
    df = df.drop_duplicates()
    numeric_columns = ["Python", "Maths", "DSA", "Attendance"]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df[numeric_columns] = df[numeric_columns].fillna(0)
    df["Attendance"] = df["Attendance"].clip(0, 100)

    for col in ["Python", "Maths", "DSA"]:
        df[col] = df[col].clip(0, 100)

    return df


def analyze_data(df):
    subjects = ["Python", "Maths", "DSA"]

    df["Average"] = df[subjects].mean(axis=1)
    df["Grade"] = df["Average"].apply(calculate_grade)

    return df


st.title("📊 Academic Performance Analytics Dashboard")
st.write("Analyze student marks, attendance, grades and academic performance.")

# Sidebar
st.sidebar.header("Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Upload student CSV file",
    type=["csv"]
)

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.error(f"Could not read uploaded file: {e}")
        st.stop()
else:
    df = load_data()

required_columns = ["Name", "Roll", "Python", "Maths", "DSA", "Attendance"]

if df.empty or not all(col in df.columns for col in required_columns):
    st.error("Dataset is missing required columns.")
    st.stop()

df = clean_data(df)
df = analyze_data(df)

# Sidebar filter
selected_grade = st.sidebar.multiselect(
    "Filter by Grade",
    options=sorted(df["Grade"].unique()),
    default=sorted(df["Grade"].unique())
)

filtered_df = df[df["Grade"].isin(selected_grade)]

# Summary metrics
st.subheader("Overall Statistics")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Students", len(filtered_df))

if len(filtered_df) > 0:
    col2.metric("Class Average", round(filtered_df["Average"].mean(), 2))
    col3.metric("Highest Average", round(filtered_df["Average"].max(), 2))
    col4.metric("Average Attendance", round(filtered_df["Attendance"].mean(), 2))
else:
    col2.metric("Class Average", 0)
    col3.metric("Highest Average", 0)
    col4.metric("Average Attendance", 0)

# Student data table
st.subheader("Student Records")
st.dataframe(filtered_df, use_container_width=True)

# Topper
if not filtered_df.empty:
    topper = filtered_df.loc[filtered_df["Average"].idxmax()]
    st.success(
        f"Topper: {topper['Name']} | "
        f"Average: {topper['Average']:.2f} | "
        f"Grade: {topper['Grade']}"
    )

# Subject performance
st.subheader("Subject-wise Average")

subjects = ["Python", "Maths", "DSA"]

subject_avg = filtered_df[subjects].mean()

fig, ax = plt.subplots()
subject_avg.plot(kind="bar", ax=ax)
ax.set_ylabel("Average Marks")
ax.set_ylim(0, 100)
ax.set_title("Subject-wise Average Marks")
st.pyplot(fig)
plt.close(fig)

# Grade distribution
st.subheader("Grade Distribution")

if not filtered_df.empty:
    grade_counts = filtered_df["Grade"].value_counts()

    fig, ax = plt.subplots()
    grade_counts.plot(kind="pie", autopct="%1.1f%%", ax=ax)
    ax.set_ylabel("")
    ax.set_title("Student Grade Distribution")
    st.pyplot(fig)
    plt.close(fig)

# Attendance comparison
st.subheader("Attendance Analysis")

fig, ax = plt.subplots()
sns.barplot(
    data=filtered_df,
    x="Name",
    y="Attendance",
    ax=ax
)
ax.set_ylim(0, 100)
ax.set_ylabel("Attendance (%)")
ax.tick_params(axis="x", rotation=45)
st.pyplot(fig)
plt.close(fig)

# Marks histogram
st.subheader("Marks Distribution")

fig, ax = plt.subplots()
sns.histplot(
    filtered_df["Average"],
    bins=10,
    kde=True,
    ax=ax
)
ax.set_xlabel("Student Average")
st.pyplot(fig)
plt.close(fig)

# Correlation heatmap
st.subheader("Performance Correlation")

fig, ax = plt.subplots()
sns.heatmap(
    filtered_df[subjects + ["Attendance", "Average"]].corr(),
    annot=True,
    cmap="coolwarm",
    ax=ax
)
st.pyplot(fig)
plt.close(fig)

# Academic support
st.subheader("Students Requiring Improvement")

support_students = filtered_df[
    (filtered_df["Average"] < 50) |
    (filtered_df["Attendance"] < 75)
]

if support_students.empty:
    st.info("No students currently meet the improvement criteria.")
else:
    st.dataframe(support_students, use_container_width=True)

# Download cleaned dataset
st.subheader("Download Reports")

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Analyzed Student Dataset",
    data=csv_data,
    file_name="academic_report.csv",
    mime="text/csv"
)
