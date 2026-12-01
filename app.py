
import streamlit as st
import sqlite3
import re

# Page configuration
st.set_page_config(
    page_title="Student Management System",
    page_icon="🎓",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}

[data-testid="stSidebar"] {
    background-color: #172554;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

h1, h2, h3 {
    color: #1e3a8a;
}

.stButton button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 8px 20px;
}

.stButton button:hover {
    background-color: #1d4ed8;
    color: white;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #dbeafe;
}
</style>
""", unsafe_allow_html=True)

# Database connection
conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    department TEXT,
    email TEXT,
    phone TEXT
)
""")
conn.commit()

# Sidebar navigation
st.sidebar.title("🎓 Student Portal")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Student",
        "View Students",
        "Search Student",
        "Update Student",
        "Delete Student"
    ]
)

# Dashboard
if menu == "Dashboard":

    st.title("🎓 Student Management Dashboard")
    st.write("Welcome to Student Management System!")

    cursor.execute("SELECT COUNT(*) FROM students")
    total = cursor.fetchone()[0]

    col1, col2 = st.columns(2)

    col1.metric("Total Students", total)
    col2.metric("Departments", 5)

    st.info("Manage student records easily.")

# Add Student
elif menu == "Add Student":

    st.header("➕ Add New Student")

    with st.form("student_form"):

        name = st.text_input("Student Name")

        department = st.selectbox(
            "Department",
            ["MCA", "MBA", "BCA", "B.Sc", "B.Com"]
        )

        email = st.text_input("Email")
        phone = st.text_input("Phone Number")

        submit = st.form_submit_button("Add Student")

        if submit:

            if not name.strip():
                st.warning("Please enter student name.")

            elif not re.match(
                r"^[\w.-]+@[\w.-]+\.\w+$", email.strip()
            ):
                st.warning("Please enter a valid email.")

            elif not phone.isdigit() or len(phone) != 10:
                st.warning("Enter a valid 10-digit phone number.")

            else:

                cursor.execute("""
                INSERT INTO students
                (name, department, email, phone)
                VALUES (?, ?, ?, ?)
                """, (
                    name.strip(),
                    department,
                    email.strip(),
                    phone
                ))

                conn.commit()

                st.success("Student added successfully!")

# View Students
elif menu == "View Students":

    st.header("📋 Student Details")

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    if students:

        st.dataframe([
            {
                "Student ID": s[0],
                "Name": s[1],
                "Department": s[2],
                "Email": s[3],
                "Phone": s[4]
            }
            for s in students
        ], use_container_width=True)

    else:
        st.info("No student records found.")

# Search Student
elif menu == "Search Student":

    st.header("🔍 Search Student")

    search_id = st.number_input(
        "Enter Student ID",
        min_value=1,
        step=1,
        key="search_id"
    )

    if st.button("Search"):

        cursor.execute(
            "SELECT * FROM students WHERE id = ?",
            (search_id,)
        )

        result = cursor.fetchone()

        if result:

            st.success("Student Found!")

            st.write("Student ID:", result[0])
            st.write("Name:", result[1])
            st.write("Department:", result[2])
            st.write("Email:", result[3])
            st.write("Phone:", result[4])

        else:
            st.error("Student not found.")

# Update Student
elif menu == "Update Student":

    st.header("✏️ Update Student")

    update_id = st.number_input(
        "Enter Student ID",
        min_value=1,
        step=1,
        key="update_id"
    )

    if st.button("Load Student Details"):

        cursor.execute(
            "SELECT * FROM students WHERE id = ?",
            (update_id,)
        )

        student = cursor.fetchone()

        if student:
            st.session_state.edit_student = student
        else:
            st.error("Student not found.")

    if "edit_student" in st.session_state:

        student = st.session_state.edit_student

        with st.form("update_form"):

            new_name = st.text_input(
                "Name", value=student[1]
            )

            departments = ["MCA", "MBA", "BCA", "B.Sc", "B.Com"]

            new_department = st.selectbox(
                "Department",
                departments,
                index=departments.index(student[2])
                if student[2] in departments else 0
            )

            new_email = st.text_input(
                "Email", value=student[3]
            )

            new_phone = st.text_input(
                "Phone", value=student[4]
            )

            update = st.form_submit_button("Update Student")

            if update:

                if not new_name.strip():
                    st.warning("Please enter student name.")

                elif not re.match(
                    r"^[\w.-]+@[\w.-]+\.\w+$",
                    new_email.strip()
                ):
                    st.warning("Please enter a valid email.")

                elif not new_phone.isdigit() or len(new_phone) != 10:
                    st.warning("Enter a valid 10-digit phone number.")

                else:

                    cursor.execute("""
                    UPDATE students
                    SET name=?, department=?, email=?, phone=?
                    WHERE id=?
                    """, (
                        new_name.strip(),
                        new_department,
                        new_email.strip(),
                        new_phone,
                        student[0]
                    ))

                    conn.commit()

                    del st.session_state.edit_student

                    st.success("Student updated successfully!")
                    st.rerun()

# Delete Student
elif menu == "Delete Student":

    st.header("🗑️ Delete Student")

    delete_id = st.number_input(
        "Enter Student ID",
        min_value=1,
        step=1,
        key="delete_id"
    )

    if st.button("Delete Student"):

        cursor.execute(
            "DELETE FROM students WHERE id = ?",
            (delete_id,)
        )

        conn.commit()

        if cursor.rowcount > 0:
            st.success("Student deleted successfully!")
            st.rerun()

        else:
            st.error("Student not found.")

conn.close()
