
import streamlit as st
import sqlite3
import pandas as pd

# ---------------- DATABASE CONNECTION ----------------

conn = sqlite3.connect("students.db", check_same_thread=False)
cursor = conn.cursor()

# Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    course TEXT,
    marks REAL
)
""")

conn.commit()

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Student Management System",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Management System")
st.write("Manage student records using Streamlit and SQLite3.")

# ---------------- CREATE ----------------

st.sidebar.header("Student Operations")

menu = st.sidebar.selectbox(
    "Choose Operation",
    ["Add Student", "View Students", "Update Student", "Delete Student"]
)

if menu == "Add Student":

    st.subheader("➕ Add New Student")

    with st.form("add_form"):
        name = st.text_input("Student Name")
        age = st.number_input("Age", min_value=1, max_value=100, step=1)
        course = st.text_input("Course")
        marks = st.number_input("Marks", min_value=0.0, max_value=100.0)

        submit = st.form_submit_button("Add Student")

        if submit:
            if name.strip() and course.strip():
                cursor.execute(
                    "INSERT INTO students (name, age, course, marks) VALUES (?, ?, ?, ?)",
                    (name, age, course, marks)
                )
                conn.commit()
                st.success("Student added successfully!")
            else:
                st.error("Please enter student name and course.")

# ---------------- READ ----------------

elif menu == "View Students":

    st.subheader("📋 All Student Records")

    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()

    if data:
        df = pd.DataFrame(
            data,
            columns=["ID", "Name", "Age", "Course", "Marks"]
        )
        st.dataframe(df, use_container_width=True)
        st.info(f"Total Students: {len(data)}")
    else:
        st.warning("No student records found.")

# ---------------- UPDATE ----------------

elif menu == "Update Student":

    st.subheader("✏️ Update Student Details")

    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()

    if data:
        student_ids = [row[0] for row in data]

        selected_id = st.selectbox(
            "Select Student ID",
            student_ids
        )

        cursor.execute(
            "SELECT * FROM students WHERE id = ?",
            (selected_id,)
        )
        student = cursor.fetchone()

        with st.form("update_form"):

            name = st.text_input("Name", value=student[1])
            age = st.number_input(
                "Age", min_value=1, max_value=100,
                value=student[2]
            )
            course = st.text_input("Course", value=student[3])
            marks = st.number_input(
                "Marks", min_value=0.0, max_value=100.0,
                value=float(student[4])
            )

            update = st.form_submit_button("Update Student")

            if update:
                cursor.execute("""
                    UPDATE students
                    SET name = ?, age = ?, course = ?, marks = ?
                    WHERE id = ?
                """, (name, age, course, marks, selected_id))

                conn.commit()
                st.success("Student updated successfully!")

    else:
        st.warning("No students available to update.")

# ---------------- DELETE ----------------

elif menu == "Delete Student":

    st.subheader("🗑️ Delete Student Record")

    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()

    if data:
        student_ids = [row[0] for row in data]

        selected_id = st.selectbox(
            "Select Student ID to Delete",
            student_ids
        )

        cursor.execute(
            "SELECT name FROM students WHERE id = ?",
            (selected_id,)
        )
        student = cursor.fetchone()

        st.write("Student Name:", student[0])

        if st.button("Delete Student"):
            cursor.execute(
                "DELETE FROM students WHERE id = ?",
                (selected_id,)
            )
            conn.commit()
            st.success("Student deleted successfully!")
            st.rerun()

    else:
        st.warning("No students available to delete.")

# ---------------- FOOTER ----------------

st.sidebar.markdown("---")
st.sidebar.caption("Student Management System | SQLite3")
