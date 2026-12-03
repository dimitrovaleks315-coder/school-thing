
import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from datetime import date

st.set_page_config(
    page_title="EduPilot",
    page_icon="🎓",
    layout="wide"
)

DB = "edupilot.db"

def db():
    return sqlite3.connect(DB)

def init_db():
    with db() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            class_name TEXT
        )
        """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS grades(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT,
            grade REAL,
            date TEXT
        )
        """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS homework(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            subject TEXT,
            deadline TEXT
        )
        """)

def read(sql, params=()):
    with db() as conn:
        return pd.read_sql_query(sql, conn, params=params)

def write(sql, params=()):
    with db() as conn:
        conn.execute(sql, params)
        conn.commit()

init_db()

st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: white;
}
[data-testid="stSidebar"] {
    background: #111a30;
}
[data-testid="stMetric"] {
    background: #172440;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #354666;
}
[data-testid="stMetricValue"] {
    color: #8295ff;
}
h1,h2,h3 {
    color: #e7ebff !important;
}
div.stButton>button {
    background: linear-gradient(90deg,#617cff,#9068ff);
    color: white;
    border-radius: 10px;
    border: none;
}
.hero {
    background: linear-gradient(110deg,#243d75,#51408c);
    padding: 30px;
    border-radius: 20px;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

SUBJECTS = [
    "Mathematics", "English", "Bulgarian",
    "History", "Geography", "Biology",
    "Physics", "Chemistry", "Computer Science",
    "Art", "Physical Education"
]

students = read("SELECT * FROM students")
grades = read("""
SELECT grades.*, students.name AS student_name
FROM grades
JOIN students ON grades.student_id=students.id
""")
homework = read("SELECT * FROM homework")

averages = read("""
SELECT students.id, students.name,
AVG(grades.grade) AS average
FROM students
LEFT JOIN grades ON students.id=grades.student_id
GROUP BY students.id
ORDER BY average DESC
""")

with st.sidebar:
    st.title("🎓 EduPilot")
    st.caption("SMART TEACHER DASHBOARD")
    page = st.radio(
        "MENU",
        [
            "🏠 Dashboard",
            "👨‍🎓 Students",
            "📊 Grades",
            "📚 Homework",
            "📈 Analytics",
            "🤖 AI Teacher"
        ]
    )

# DASHBOARD

if page == "🏠 Dashboard":

    st.markdown("""
    <div class="hero">
    <h1>Welcome to EduPilot 👋</h1>
    <p>Your smart classroom management system.</p>
    </div>
    """, unsafe_allow_html=True)

    average = grades["grade"].mean() if not grades.empty else 0
    best = (
        averages.dropna(subset=["average"]).iloc[0]["name"]
        if not averages.dropna(subset=["average"]).empty
        else "N/A"
    )

    a,b,c,d = st.columns(4)
    a.metric("👨‍🎓 Students",len(students))
    b.metric("📊 Class average",f"{average:.2f}/6")
    c.metric("🏆 Best student",best)
    d.metric("📚 Homework",len(homework))

    st.subheader("🏆 Student leaderboard")

    if not averages.empty:
        st.dataframe(averages,use_container_width=True)

    left,right = st.columns(2)

    with left:
        st.subheader("Grade distribution")
        if not grades.empty:
            fig = px.histogram(
                grades,x="grade",
                color_discrete_sequence=["#8295ff"]
            )
            fig.update_layout(template="plotly_dark")
            st.plotly_chart(fig,use_container_width=True)

    with right:
        st.subheader("Top students")
        top = averages.dropna(subset=["average"]).head(5)
        if not top.empty:
            fig = px.bar(
                top,x="average",y="name",
                orientation="h",
                color="average",
                color_continuous_scale="Viridis"
            )
            fig.update_layout(template="plotly_dark")
            st.plotly_chart(fig,use_container_width=True)

# STUDENTS

elif page == "👨‍🎓 Students":

    st.title("👨‍🎓 Student management")

    tab1,tab2,tab3 = st.tabs([
        "Add student","Student list","Delete student"
    ])

    with tab1:
        with st.form("student_form"):
            name = st.text_input("Student name")
            class_name = st.text_input("Class")
            submitted = st.form_submit_button("Add student")

            if submitted:
                if name.strip():
                    write(
                        "INSERT INTO students(name,class_name) VALUES(?,?)",
                        (name,class_name)
                    )
                    st.success("Student added!")
                    st.rerun()
                else:
                    st.error("Enter a name.")

    with tab2:
        st.dataframe(students,use_container_width=True)

    with tab3:
        if not students.empty:
            sid = st.selectbox(
                "Choose student",
                students["id"],
                format_func=lambda x: students.loc[
                    students["id"]==x,"name"
                ].iloc[0]
            )

            if st.button("Delete student"):
                with db() as conn:
                    conn.execute("DELETE FROM grades WHERE student_id=?",(int(sid),))
                    conn.execute("DELETE FROM students WHERE id=?",(int(sid),))
                    conn.commit()
                st.rerun()

# GRADES

elif page == "📊 Grades":

    st.title("📊 Grade management")

    if students.empty:
        st.warning("Add students first.")
    else:
        with st.form("grade_form"):
            sid = st.selectbox(
                "Student",
                students["id"],
                format_func=lambda x: students.loc[
                    students["id"]==x,"name"
                ].iloc[0]
            )

            subject = st.selectbox("Subject",SUBJECTS)
            grade = st.number_input(
                "Grade",min_value=2.0,max_value=6.0,
                value=5.0,step=0.5
            )
            grade_date = st.date_input("Date",date.today())

            submitted = st.form_submit_button("Save grade")

            if submitted:
                write(
                    """INSERT INTO grades
                    (student_id,subject,grade,date)
                    VALUES(?,?,?,?)""",
                    (int(sid),subject,grade,str(grade_date))
                )
                st.success("Grade saved!")
                st.rerun()

    st.subheader("All grades")
    st.dataframe(grades,use_container_width=True)

    st.subheader("Student averages")
    st.dataframe(averages,use_container_width=True)

# HOMEWORK

elif page == "📚 Homework":

    st.title("📚 Homework management")

    with st.form("homework_form"):
        title = st.text_input("Homework title")
        subject = st.selectbox("Subject",SUBJECTS)
        deadline = st.date_input("Deadline")

        submitted = st.form_submit_button("Create homework")

        if submitted:
            if title.strip():
                write(
                    """INSERT INTO homework(title,subject,deadline)
                    VALUES(?,?,?)""",
                    (title,subject,str(deadline))
                )
                st.success("Homework created!")
                st.rerun()
            else:
                st.error("Enter a title.")

    st.subheader("All assignments")
    st.dataframe(homework,use_container_width=True)

# ANALYTICS

elif page == "📈 Analytics":

    st.title("📈 Academic analytics")

    if grades.empty:
        st.info("Add grades to see analytics.")
    else:
        a,b,c,d = st.columns(4)

        a.metric("Mean",f"{grades['grade'].mean():.2f}")
        b.metric("Median",f"{grades['grade'].median():.2f}")
        c.metric("Highest",f"{grades['grade'].max():.2f}")
        d.metric("Lowest",f"{grades['grade'].min():.2f}")

        stats = grades.groupby("subject")["grade"].mean().reset_index()

        fig = px.bar(
            stats,x="subject",y="grade",
            color="grade",
            color_continuous_scale="Viridis"
        )
        fig.update_layout(template="plotly_dark")
        st.plotly_chart(fig,use_container_width=True)

        st.subheader("Individual student report")

        selected = st.selectbox(
            "Student",
            students["name"].tolist()
        )

        individual = grades[grades["student_name"]==selected]

        if not individual.empty:
            st.metric(
                "Average",
                f"{individual['grade'].mean():.2f}/6"
            )

            fig = px.line(
                individual.sort_values("date"),
                x="date",y="grade",
                color="subject",markers=True
            )
            fig.update_layout(template="plotly_dark")
            st.plotly_chart(fig,use_container_width=True)

# AI TEACHER

elif page == "🤖 AI Teacher":

    st.title("🤖 EduPilot AI Teacher")

    st.markdown("""
    <div class="hero">
    <h2>Hello, teacher! 👋</h2>
    <p>Your personal classroom assistant.</p>
    </div>
    """,unsafe_allow_html=True)

    def answer(question):

        q = question.lower()

        if "best" in q or "top student" in q:
            valid = averages.dropna(subset=["average"])
            if valid.empty:
                return "No grades available yet."
            row = valid.iloc[0]
            return f"The best student is {row['name']} with {row['average']:.2f}."

        if "average" in q or "mean" in q:
            if grades.empty:
                return "No grades available."
            return f"The class average is {grades['grade'].mean():.2f}."

        if "student" in q:
            return f"There are {len(students)} students."

        if "homework" in q:
            return f"There are {len(homework)} assignments."

        if "weak" in q or "lowest" in q:
            valid = averages.dropna(subset=["average"]).sort_values("average")
            if valid.empty:
                return "No grades available."
            return "\n".join(
                f"{r['name']}: {r['average']:.2f}"
                for _,r in valid.head(5).iterrows()
            )

        return "Ask me about the best student, averages, students or homework!"

    if "chat" not in st.session_state:
        st.session_state.chat = []

    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    question = st.chat_input("Ask your teacher assistant...")

    if question:
        st.session_state.chat.append({
            "role":"user","content":question
        })

        response = answer(question)

        st.session_state.chat.append({
            "role":"assistant","content":response
        })

        st.rerun()

    if st.button("Clear conversation"):
        st.session_state.chat = []
        st.rerun()
