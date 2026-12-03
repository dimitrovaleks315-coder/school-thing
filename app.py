```python
import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
from pathlib import Path
import random

# =========================================================
# CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ClassroomOS | Teacher Workspace",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = Path(__file__).parent / "classroom.db"

SUBJECTS = [
    "Mathematics", "Bulgarian Language", "English",
    "History", "Geography", "Biology", "Physics",
    "Chemistry", "Informatics", "Literature"
]

CLASSES = ["8A", "8B", "9A", "9B", "10A", "10B"]

# =========================================================
# PREMIUM DESIGN
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, #20234b 0%, transparent 35%),
        linear-gradient(135deg, #090d1b, #10152b 60%, #111329);
    color: #f1f3ff;
}

[data-testid="stSidebar"] {
    background: #101629;
    border-right: 1px solid #252b48;
}

[data-testid="stSidebar"] * {
    color: #e3e7ff;
}

h1, h2, h3 {
    color: #f4f5ff !important;
    font-weight: 800 !important;
}

p, label, span {
    color: #c1c8df;
}

.hero {
    background: linear-gradient(120deg, #202b5b, #5136a8, #2864a9);
    padding: 35px;
    border-radius: 22px;
    margin-bottom: 25px;
    border: 1px solid #6575ca;
    box-shadow: 0 15px 50px #00000030;
}

.hero h1 {
    font-size: 34px;
    margin-bottom: 8px;
}

.hero p {
    color: #e0e5ff;
}

.metric-card {
    background: linear-gradient(145deg, #1a2340, #151b31);
    border: 1px solid #303c65;
    border-radius: 17px;
    padding: 22px;
    min-height: 135px;
}

.metric-label {
    color: #aab5d7;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    font-size: 30px;
    color: white;
    font-weight: 800;
    margin-top: 12px;
}

.metric-icon {
    font-size: 24px;
}

.panel {
    background: #151d35;
    border: 1px solid #293655;
    padding: 23px;
    border-radius: 18px;
    margin-bottom: 18px;
}

.section-label {
    color: #a8b4db;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.stButton > button {
    background: linear-gradient(100deg, #7055e8, #477ce5);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 20px;
    font-weight: 700;
    transition: 0.2s;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 5px 20px #6555df70;
    color: white;
}

.stTextInput input, .stNumberInput input,
.stDateInput input, .stSelectbox div[data-baseweb="select"] {
    background-color: #202a45 !important;
    color: white !important;
    border-radius: 9px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #293655;
    border-radius: 12px;
}

hr {
    border-color: #293655;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# DATABASE
# =========================================================

def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_database():
    with get_connection() as conn:

        conn.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            class_name TEXT NOT NULL,
            email TEXT,
            parent_name TEXT,
            parent_phone TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            grade REAL NOT NULL CHECK(grade >= 2 AND grade <= 6),
            grade_type TEXT,
            description TEXT,
            grade_date TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS homework (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            class_name TEXT NOT NULL,
            description TEXT,
            deadline TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            homework_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            status TEXT DEFAULT 'Missing',
            score REAL,
            feedback TEXT,
            UNIQUE(homework_id, student_id),
            FOREIGN KEY(homework_id) REFERENCES homework(id)
                ON DELETE CASCADE,
            FOREIGN KEY(student_id) REFERENCES students(id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL,
            UNIQUE(student_id, attendance_date),
            FOREIGN KEY(student_id) REFERENCES students(id)
                ON DELETE CASCADE
        );
        """)


# =========================================================
# DEMO DATA
# =========================================================

def seed_demo_data():

    with get_connection() as conn:

        count = conn.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        if count > 0:
            return

        names = [
            ("Ivan Petrov", "8A"),
            ("Maria Ivanova", "8A"),
            ("Georgi Dimitrov", "8A"),
            ("Elena Georgieva", "8A"),
            ("Nikolay Stoyanov", "8A"),
            ("Victoria Nikolova", "8A"),
            ("Alexander Todorov", "8B"),
            ("Sofia Koleva", "8B"),
            ("Daniel Hristov", "8B"),
            ("Gabriela Marinova", "8B"),
            ("Martin Angelov", "8B"),
            ("Kristina Vasileva", "8B")
        ]

        student_ids = []

        for name, class_name in names:
            cursor = conn.execute("""
                INSERT INTO students(name, class_name)
                VALUES (?, ?)
            """, (name, class_name))

            student_ids.append(cursor.lastrowid)

        random.seed(42)

        for student_id in student_ids:
            for subject in SUBJECTS[:6]:
                for _ in range(3):
                    conn.execute("""
                        INSERT INTO grades(
                            student_id, subject, grade,
                            grade_type, description, grade_date
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        student_id,
                        subject,
                        random.choice([3, 4, 4, 5, 5, 6]),
                        random.choice(["Test", "Homework", "Oral"]),
                        "Demo assessment",
                        (date.today() - timedelta(
                            days=random.randint(1, 100)
                        )).isoformat()
                    ))

        for i in range(8):
            subject = SUBJECTS[i % len(SUBJECTS)]

            cursor = conn.execute("""
                INSERT INTO homework(
                    title, subject, class_name,
                    description, deadline
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                f"{subject} Assignment {i + 1}",
                subject,
                CLASSES[i % 2],
                "Complete the assigned exercises.",
                (date.today() + timedelta(days=i - 2)).isoformat()
            ))

            homework_id = cursor.lastrowid

            target_students = conn.execute("""
                SELECT id FROM students WHERE class_name = ?
            """, (CLASSES[i % 2],)).fetchall()

            for (student_id,) in target_students:
                status = random.choice([
                    "Submitted", "Submitted", "Late", "Missing"
                ])

                conn.execute("""
                    INSERT INTO submissions(
                        homework_id, student_id, status, score
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    homework_id,
                    student_id,
                    status,
                    random.randint(3, 6)
                    if status in ["Submitted", "Late"] else None
                ))

        for student_id in student_ids:
            for days_ago in range(30):
                if random.random() < 0.75:
                    status = random.choices(
                        ["Present", "Absent", "Late"],
                        weights=[85, 10, 5]
                    )[0]

                    attendance_date = (
                        date.today() - timedelta(days=days_ago)
                    ).isoformat()

                    conn.execute("""
                        INSERT OR IGNORE INTO attendance(
                            student_id, attendance_date, status
                        )
                        VALUES (?, ?, ?)
                    """, (student_id, attendance_date, status))


init_database()
seed_demo_data()


# =========================================================
# DATABASE HELPERS
# =========================================================

def read_sql(query, params=()):
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)


def execute_sql(query, params=()):
    with get_connection() as conn:
        cursor = conn.execute(query, params)
        return cursor.lastrowid


def get_students():
    return read_sql("SELECT * FROM students ORDER BY name")


def get_grades():
    return read_sql("""
        SELECT g.*, s.name, s.class_name
        FROM grades g
        JOIN students s ON s.id = g.student_id
        ORDER BY g.grade_date DESC, g.id DESC
    """)


def get_homework():
    return read_sql("""
        SELECT h.*,
            COUNT(sub.id) AS total_students,
            SUM(CASE WHEN sub.status IN ('Submitted','Late')
                THEN 1 ELSE 0 END) AS submitted
        FROM homework h
        LEFT JOIN submissions sub ON h.id = sub.homework_id
        GROUP BY h.id
        ORDER BY h.deadline
    """)


def get_averages():
    return read_sql("""
        SELECT s.id, s.name, s.class_name,
               ROUND(AVG(g.grade), 2) AS average,
               COUNT(g.id) AS grade_count
        FROM students s
        LEFT JOIN grades g ON s.id = g.student_id
        GROUP BY s.id
        ORDER BY average DESC
    """)


def metric_card(label, value, icon):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def page_header(title, subtitle):
    st.markdown(f"""
    <div class="hero">
        <div class="section-label">CLASSROOMOS / WORKSPACE</div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("# 🎓 ClassroomOS")
    st.caption("TEACHER MANAGEMENT SYSTEM")

    st.divider()

    pages = {
        "Dashboard": "🏠",
        "Students": "👨‍🎓",
        "Grades": "📚",
        "Homework": "📝",
        "Attendance": "📅",
        "Analytics": "📊",
        "Chatbot": "🤖",
        "Reports": "📥",
        "Settings": "⚙️"
    }

    page = st.radio(
        "NAVIGATION",
        list(pages.keys()),
        format_func=lambda x: f"{pages[x]}  {x}"
    )

    st.divider()

    st.markdown("**Academic Workspace**")
    st.caption("School year 2026–2027")
    st.caption("● Database connected")


# =========================================================
# DASHBOARD
# =========================================================

if page == "Dashboard":

    page_header(
        "Good morning, Teacher 👋",
        "Welcome to your classroom overview. Here's what's happening today."
    )

    students = get_students()
    grades = get_grades()
    averages = get_averages()
    homework = get_homework()

    total_students = len(students)
    total_grades = len(grades)

    overall_average = (
        grades["grade"].mean() if not grades.empty else 0
    )

    total_homework = len(homework)

    cols = st.columns(4)

    with cols[0]:
        metric_card("TOTAL STUDENTS", total_students, "👨‍🎓")

    with cols[1]:
        metric_card("OVERALL AVERAGE", f"{overall_average:.2f}", "⭐")

    with cols[2]:
        metric_card("TOTAL GRADES", total_grades, "📚")

    with cols[3]:
        metric_card("HOMEWORK TASKS", total_homework, "📝")

    st.write("")

    left, right = st.columns([1.5, 1])

    with left:

        st.markdown("### 📈 Subject performance")

        if not grades.empty:

            subject_avg = grades.groupby(
                "subject"
            )["grade"].mean().reset_index()

            fig = px.bar(
                subject_avg,
                x="subject",
                y="grade",
                color="grade",
                color_continuous_scale=["#ef6a8a", "#8c70ef", "#42c5e8"],
                range_y=[2, 6]
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=350,
                showlegend=False,
                coloraxis_showscale=False,
                margin=dict(l=10, r=10, t=20, b=70)
            )

            st.plotly_chart(fig, use_container_width=True)

    with right:

        st.markdown("### 🏆 Top students")

        top = averages.dropna(subset=["average"]).head(5)

        for i, row in top.iterrows():
            st.markdown(f"""
            <div class="panel">
                <b>#{i + 1} {row['name']}</b>
                <br>
                <span>{row['class_name']}</span>
                <h3 style="color:#9e8aff">{row['average']:.2f}</h3>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("### 🕒 Recent grades")

    st.dataframe(
        grades[[
            "name", "class_name", "subject",
            "grade", "grade_type", "grade_date"
        ]].head(10),
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# STUDENTS
# =========================================================

elif page == "Students":

    page_header(
        "Students",
        "Manage your students and explore their academic profiles."
    )

    tab1, tab2, tab3 = st.tabs([
        "All students", "Add student", "Student profile"
    ])

    with tab1:

        students = get_students()

        search = st.text_input("🔎 Search students")

        if search:
            students = students[
                students["name"].str.contains(
                    search, case=False, na=False
                )
            ]

        class_filter = st.selectbox(
            "Filter by class",
            ["All"] + CLASSES
        )

        if class_filter != "All":
            students = students[
                students["class_name"] == class_filter
            ]

        st.dataframe(
            students,
            use_container_width=True,
            hide_index=True
        )

        if not students.empty:

            delete_id = st.selectbox(
                "Select student to delete",
                students["id"],
                format_func=lambda x: students.loc[
                    students["id"] == x, "name"
                ].iloc[0]
            )

            if st.button("🗑️ Delete selected student"):
                execute_sql(
                    "DELETE FROM students WHERE id = ?",
                    (int(delete_id),)
                )
                st.success("Student deleted.")
                st.rerun()

    with tab2:

        with st.form("add_student"):

            name = st.text_input("Full name")
            class_name = st.selectbox("Class", CLASSES)
            email = st.text_input("Email")
            parent = st.text_input("Parent / Guardian")
            phone = st.text_input("Parent phone")
            notes = st.text_area("Additional notes")

            submitted = st.form_submit_button("Add student")

            if submitted:

                if not name.strip():
                    st.error("Please enter a student name.")

                else:

                    execute_sql("""
                        INSERT INTO students(
                            name, class_name, email,
                            parent_name, parent_phone, notes
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        name.strip(),
                        class_name,
                        email,
                        parent,
                        phone,
                        notes
                    ))

                    st.success("Student added successfully!")
                    st.rerun()

    with tab3:

        students = get_students()

        if not students.empty:

            student_id = st.selectbox(
                "Choose student",
                students["id"],
                format_func=lambda x: students.loc[
                    students["id"] == x, "name"
                ].iloc[0]
            )

            student = students[
                students["id"] == student_id
            ].iloc[0]

            st.markdown("### 👨‍🎓 " + student["name"])

            st.write("Class:", student["class_name"])
            st.write("Email:", student["email"] or "Not provided")
            st.write("Guardian:", student["parent_name"] or "Not provided")

            student_grades = read_sql("""
                SELECT * FROM grades
                WHERE student_id = ?
                ORDER BY grade_date DESC
            """, (int(student_id),))

            if not student_grades.empty:

                average = student_grades["grade"].mean()

                metric_card(
                    "STUDENT AVERAGE",
                    f"{average:.2f}",
                    "⭐"
                )

                st.markdown("### Grade history")

                st.dataframe(
                    student_grades,
                    use_container_width=True,
                    hide_index=True
                )

            attendance = read_sql("""
                SELECT * FROM attendance
                WHERE student_id = ?
                ORDER BY attendance_date DESC
            """, (int(student_id),))

            st.markdown("### Attendance history")

            st.dataframe(
                attendance,
                use_container_width=True,
                hide_index=True
            )


# =========================================================
# GRADES
# =========================================================

elif page == "Grades":

    page_header(
        "Grade management",
        "Record, review and analyse student academic performance."
    )

    tab1, tab2 = st.tabs(["Add grade", "All grades"])

    students = get_students()

    with tab1:

        if not students.empty:

            with st.form("add_grade"):

                student_id = st.selectbox(
                    "Student",
                    students["id"],
                    format_func=lambda x: students.loc[
                        students["id"] == x, "name"
                    ].iloc[0]
                )

                subject = st.selectbox("Subject", SUBJECTS)

                grade = st.selectbox(
                    "Grade",
                    [2, 3, 4, 5, 6]
                )

                grade_type = st.selectbox(
                    "Grade type",
                    ["Test", "Homework", "Oral", "Project", "Exam"]
                )

                description = st.text_input("Description")
                grade_date = st.date_input("Date", date.today())

                if st.form_submit_button("Save grade"):

                    execute_sql("""
                        INSERT INTO grades(
                            student_id, subject, grade,
                            grade_type, description, grade_date
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        int(student_id),
                        subject,
                        grade,
                        grade_type,
                        description,
                        grade_date.isoformat()
                    ))

                    st.success("Grade saved!")
                    st.rerun()

    with tab2:

        grades = get_grades()

        if not grades.empty:

            st.dataframe(
                grades,
                use_container_width=True,
                hide_index=True
            )

            grade_id = st.selectbox(
                "Select grade to delete",
                grades["id"]
            )

            if st.button("Delete grade"):
                execute_sql(
                    "DELETE FROM grades WHERE id = ?",
                    (int(grade_id),)
                )
                st.success("Grade deleted.")
                st.rerun()

            st.markdown("### Subject averages")

            subject_avg = grades.groupby(
                "subject"
            )["grade"].mean().reset_index()

            st.dataframe(
                subject_avg,
                use_container_width=True,
                hide_index=True
            )


# =========================================================
# HOMEWORK
# =========================================================

elif page == "Homework":

    page_header(
        "Homework center",
        "Create assignments and monitor student submissions."
    )

    tab1, tab2 = st.tabs([
        "Create assignment", "Assignments & submissions"
    ])

    with tab1:

        with st.form("create_homework"):

            title = st.text_input("Assignment title")
            subject = st.selectbox("Subject", SUBJECTS)
            class_name = st.selectbox("Class", CLASSES)
            description = st.text_area("Instructions")
            deadline = st.date_input(
                "Deadline",
                date.today() + timedelta(days=7)
            )

            if st.form_submit_button("Create assignment"):

                if title.strip():

                    homework_id = execute_sql("""
                        INSERT INTO homework(
                            title, subject, class_name,
                            description, deadline
                        )
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        title.strip(),
                        subject,
                        class_name,
                        description,
                        deadline.isoformat()
                    ))

                    students = read_sql(
                        "SELECT id FROM students WHERE class_name = ?",
                        (class_name,)
                    )

                    for student_id in students["id"]:
                        execute_sql("""
                            INSERT INTO submissions(
                                homework_id, student_id, status
                            )
                            VALUES (?, ?, 'Missing')
                        """, (homework_id, int(student_id)))

                    st.success("Assignment created!")
                    st.rerun()

                else:
                    st.error("Enter an assignment title.")

    with tab2:

        homework = read_sql("""
            SELECT * FROM homework ORDER BY deadline
        """)

        if not homework.empty:

            assignment_id = st.selectbox(
                "Choose assignment",
                homework["id"],
                format_func=lambda x: homework.loc[
                    homework["id"] == x, "title"
                ].iloc[0]
            )

            submissions = read_sql("""
                SELECT sub.*, s.name
                FROM submissions sub
                JOIN students s ON s.id = sub.student_id
                WHERE sub.homework_id = ?
            """, (int(assignment_id),))

            st.dataframe(
                submissions,
                use_container_width=True,
                hide_index=True
            )

            if not submissions.empty:

                student_id = st.selectbox(
                    "Student",
                    submissions["student_id"],
                    format_func=lambda x: submissions.loc[
                        submissions["student_id"] == x, "name"
                    ].iloc[0]
                )

                status = st.selectbox(
                    "Submission status",
                    ["Submitted", "Late", "Missing"]
                )

                score = st.number_input(
                    "Score",
                    min_value=0.0,
                    max_value=100.0,
                    value=0.0
                )

                feedback = st.text_area("Teacher feedback")

                if st.button("Update submission"):

                    execute_sql("""
                        UPDATE submissions
                        SET status = ?, score = ?, feedback = ?
                        WHERE homework_id = ? AND student_id = ?
                    """, (
                        status,
                        score if status != "Missing" else None,
                        feedback,
                        int(assignment_id),
                        int(student_id)
                    ))

                    st.success("Submission updated!")
                    st.rerun()


# =========================================================
# ATTENDANCE
# =========================================================

elif page == "Attendance":

    page_header(
        "Attendance",
        "Track daily presence, absences and lateness."
    )

    students = get_students()

    if not students.empty:

        selected_date = st.date_input(
            "Attendance date",
            date.today()
        )

        class_name = st.selectbox("Class", CLASSES)

        class_students = students[
            students["class_name"] == class_name
        ]

        for _, student in class_students.iterrows():

            col1, col2 = st.columns([2, 1])

            with col1:
                st.write("👤 " + student["name"])

            with col2:

                previous = read_sql("""
                    SELECT status FROM attendance
                    WHERE student_id = ? AND attendance_date = ?
                """, (
                    int(student["id"]),
                    selected_date.isoformat()
                ))

                current = (
                    previous.iloc[0]["status"]
                    if not previous.empty else "Present"
                )

                status = st.selectbox(
                    "Status",
                    ["Present", "Absent", "Late"],
                    index=["Present", "Absent", "Late"].index(current),
                    key=f"attendance_{student['id']}"
                )

                if st.button(
                    "Save",
                    key=f"save_attendance_{student['id']}"
                ):

                    with get_connection() as conn:
                        conn.execute("""
                            INSERT INTO attendance(
                                student_id, attendance_date, status
                            )
                            VALUES (?, ?, ?)
                            ON CONFLICT(student_id, attendance_date)
                            DO UPDATE SET status = excluded.status
                        """, (
                            int(student["id"]),
                            selected_date.isoformat(),
                            status
                        ))

                    st.success(f"Saved for {student['name']}")

    st.markdown("### Attendance statistics")

    attendance = read_sql("""
        SELECT a.*, s.name, s.class_name
        FROM attendance a
        JOIN students s ON s.id = a.student_id
    """)

    if not attendance.empty:

        stats = attendance["status"].value_counts()

        fig = px.pie(
            values=stats.values,
            names=stats.index,
            hole=0.55,
            color_discrete_sequence=[
                "#43c7a6", "#ed6688", "#f0bb62"
            ]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=350
        )

        st.plotly_chart(fig, use_container_width=True)


# =========================================================
# ANALYTICS
# =========================================================

elif page == "Analytics":

    page_header(
        "Academic analytics",
        "Explore academic performance, student rankings and trends."
    )

    grades = get_grades()
    averages = get_averages()

    if not grades.empty:

        col1, col2, col3 = st.columns(3)

        with col1:
            metric_card(
                "HIGHEST GRADE",
                grades["grade"].max(),
                "🏆"
            )

        with col2:
            metric_card(
                "LOWEST GRADE",
                grades["grade"].min(),
                "📉"
            )

        with col3:
            metric_card(
                "MEDIAN GRADE",
                f"{grades['grade'].median():.2f}",
                "📊"
            )

        st.markdown("### Grade distribution")

        fig = px.histogram(
            grades,
            x="grade",
            nbins=9,
            color_discrete_sequence=["#8065ed"]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("### Class comparison")

        class_avg = grades.groupby(
            "class_name"
        )["grade"].mean().reset_index()

        fig = px.bar(
            class_avg,
            x="class_name",
            y="grade",
            color="grade",
            color_continuous_scale="Purples",
            range_y=[2, 6]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("### Student rankings")

        st.dataframe(
            averages,
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# DATABASE-AWARE CHATBOT
# =========================================================

elif page == "Chatbot":

    page_header(
        "Classroom Assistant",
        "Ask questions about your students, grades and attendance."
    )

    st.info(
        "This assistant uses Python and your SQLite database. "
        "It does not use external AI APIs or language models."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    def answer_question(question):

        q = question.lower()

        grades = get_grades()
        averages = get_averages()

        if any(x in q for x in ["best student", "top student", "най-добр"]):

            top = averages.dropna(subset=["average"]).head(1)

            if top.empty:
                return "There are no grades yet."

            row = top.iloc[0]

            return (
                f"🏆 Best student: **{row['name']}**\n\n"
                f"Class: {row['class_name']}\n\n"
                f"Average: **{row['average']:.2f}**"
            )

        if "average" in q or "среден успех" in q:

            if grades.empty:
                return "No grades are available."

            return (
                f"The overall academic average is "
                f"**{grades['grade'].mean():.2f}**."
            )

        if "lowest" in q or "най-нисък" in q:

            low = averages.dropna(
                subset=["average"]
            ).sort_values("average").head(5)

            return "Students with the lowest averages:\n\n" + "\n".join(
                f"- {r['name']}: {r['average']:.2f}"
                for _, r in low.iterrows()
            )

        if "absence" in q or "absent" in q or "отсъств" in q:

            attendance = read_sql("""
                SELECT s.name, COUNT(*) AS absences
                FROM attendance a
                JOIN students s ON s.id = a.student_id
                WHERE a.status = 'Absent'
                GROUP BY s.id
                ORDER BY absences DESC
            """)

            if attendance.empty:
                return "There are no recorded absences."

            row = attendance.iloc[0]

            return (
                f"Most absences: **{row['name']}** "
                f"({row['absences']} absences)."
            )

        if "missing homework" in q or "липсващ" in q:

            missing = read_sql("""
                SELECT h.title, s.name
                FROM submissions sub
                JOIN homework h ON h.id = sub.homework_id
                JOIN students s ON s.id = sub.student_id
                WHERE sub.status = 'Missing'
                ORDER BY h.title
            """)

            if missing.empty:
                return "No missing homework assignments."

            return "Missing homework:\n\n" + "\n".join(
                f"- {r['name']} — {r['title']}"
                for _, r in missing.iterrows()
            )

        if "8a" in q or "8b" in q:

            class_name = "8a" if "8a" in q else "8b"

            result = grades[
                grades["class_name"].str.lower() == class_name
            ]

            if result.empty:
                return f"No grades found for {class_name.upper()}."

            return (
                f"Average for {class_name.upper()}: "
                f"**{result['grade'].mean():.2f}**."
            )

        students = get_students()

        for _, student in students.iterrows():

            name = student["name"].lower()

            if name in q:

                student_grades = grades[
                    grades["student_id"] == student["id"]
                ]

                if student_grades.empty:
                    return f"{student['name']} has no grades yet."

                average = student_grades["grade"].mean()

                return (
                    f"📚 **{student['name']}**\n\n"
                    f"Class: {student['class_name']}\n\n"
                    f"Average: **{average:.2f}**\n\n"
                    f"Total grades: {len(student_grades)}"
                )

        return (
            "I couldn't identify that question.\n\n"
            "Try asking:\n"
            "- Who is the best student?\n"
            "- What is the overall average?\n"
            "- Which students have the lowest averages?\n"
            "- What is the average grade of 8A?\n"
            "- Who has the most absences?\n"
            "- Which homework is missing?"
        )

    question = st.chat_input(
        "Ask something about your classroom..."
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        response = answer_question(question)

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()


# =========================================================
# REPORTS
# =========================================================

elif page == "Reports":

    page_header(
        "Reports & exports",
        "Download your academic information and database backups."
    )

    students = get_students()
    grades = get_grades()
    homework = get_homework()
    rankings = get_averages()

    st.markdown("### 📥 Export data")

    reports = [
        ("Students", students),
        ("Grades", grades),
        ("Homework", homework),
        ("Rankings", rankings)
    ]

    for name, dataframe in reports:

        st.markdown(f"**{name} report**")

        st.download_button(
            f"Download {name} CSV",
            dataframe.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"classroomos_{name.lower()}.csv",
            mime="text/csv",
            key=f"download_{name}"
        )

    st.divider()

    st.markdown("### 💾 Database backup")

    if DB_PATH.exists():

        st.download_button(
            "Download SQLite backup",
            DB_PATH.read_bytes(),
            file_name="classroomos_backup.db",
            mime="application/octet-stream"
        )


# =========================================================
# SETTINGS
# =========================================================

elif page == "Settings":

    page_header(
        "Settings",
        "Application information and database management."
    )

    st.markdown("### Application")

    st.markdown("""
    <div class="panel">
        <h3>🎓 ClassroomOS V2</h3>
        <p>Professional Teacher Management Platform</p>
        <p>Python · Streamlit · SQLite · Pandas · Plotly</p>
        <p>Version 2.0</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Database information")

    st.write("Database:", str(DB_PATH))
    st.write(
        "Database size:",
        f"{DB_PATH.stat().st_size / 1024:.2f} KB"
        if DB_PATH.exists() else "Not found"
    )

    students = get_students()
    grades = get_grades()

    c1, c2 = st.columns(2)

    with c1:
        metric_card("STUDENTS", len(students), "👨‍🎓")

    with c2:
        metric_card("GRADES", len(grades), "📚")

    st.divider()

    st.markdown("### Demo data")

    if st.button("Load demo data if database is empty"):
        seed_demo_data()
        st.success("Demo data check completed.")
        st.rerun()

    st.divider()

    st.markdown("### ⚠️ Danger zone")

    st.warning(
        "Deleting all records permanently removes students, grades, "
        "homework and attendance. Download a backup first."
    )

    confirm = st.checkbox(
        "I understand that this action cannot be undone."
    )

    if st.button(
        "Delete ALL database records",
        disabled=not confirm
    ):

        with get_connection() as conn:

            conn.execute("DELETE FROM attendance")
            conn.execute("DELETE FROM submissions")
            conn.execute("DELETE FROM grades")
            conn.execute("DELETE FROM homework")
            conn.execute("DELETE FROM students")

        st.success("All database records deleted.")
        st.rerun()


# =========================================================
# FOOTER
# =========================================================

st.markdown("""
<br><hr>
<div style="text-align:center; color:#687595; padding:15px;">
    CLASSROOMOS V2 · TEACHER WORKSPACE · POWERED BY PYTHON
</div>
""", unsafe_allow_html=True)
```
