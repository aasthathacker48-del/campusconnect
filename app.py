
import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

st.set_page_config(
    page_title="CampusConnect",
    page_icon="🎓",
    layout="wide"
)

DB = "campusconnect.db"

def connect():
    return sqlite3.connect(DB)

def setup():
    con = connect()
    cur = con.cursor()

    cur.execute("""CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, category TEXT, title TEXT,
        content TEXT, created TEXT)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, skill TEXT, offering TEXT,
        contact TEXT, created TEXT)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS resources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT, subject TEXT, semester TEXT,
        link TEXT, created TEXT)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT, event_date TEXT,
        venue TEXT, description TEXT)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS lost_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, item TEXT, item_type TEXT,
        location TEXT, contact TEXT, created TEXT)""")

    columns = [
        row[1] for row in cur.execute(
            "PRAGMA table_info(resources)"
        ).fetchall()
    ]

    if "description" not in columns:
        cur.execute("ALTER TABLE resources ADD COLUMN description TEXT")

    con.commit()
    con.close()


def save(query, values):
    con = connect()
    con.execute(query, values)
    con.commit()
    con.close()


def read(table):
    con = connect()
    data = pd.read_sql_query(
        f"SELECT * FROM {table} ORDER BY id DESC", con
    )
    con.close()
    return data


setup()

st.markdown("""
<style>
.stApp {
    background-color: #f5f3ff;
}
h1, h2, h3 {
    color: #5b21b6;
}
div.stButton > button,
div.stFormSubmitButton > button {
    background-color: #6d28d9;
    color: white;
    border-radius: 10px;
    border: none;
}
.card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #e5ddff;
    margin-bottom: 14px;
}
</style>
""", unsafe_allow_html=True)

st.title("🎓 CampusConnect")
st.caption("Your Campus. Your Community. Your Space.")

menu = [
    "🏠 Home",
    "💬 Community",
    "🤝 Skill Exchange",
    "📚 Study Zone",
    "🔎 Lost & Found",
    "🎉 Campus Events"
]

page = st.radio(
    "Menu", menu, horizontal=True,
    label_visibility="collapsed"
)

st.divider()

# HOME
if page == "🏠 Home":

    st.title("Welcome to CampusConnect! 👋")
    st.write("Connect, share, learn and grow with your campus community.")

    posts = read("posts")
    skills = read("skills")
    resources = read("resources")
    events = read("events")
    items = read("lost_items")

    a, b, c = st.columns(3)
    a.metric("Community Posts", len(posts))
    b.metric("Skills Shared", len(skills))
    c.metric("Study Resources", len(resources))

    a, b = st.columns(2)
    a.metric("Lost & Found", len(items))
    b.metric("Campus Events", len(events))

    st.subheader("✨ Explore CampusConnect")

    st.markdown("""
    <div class="card">💬 <b>Community</b><br>Share thoughts and announcements.</div>
    <div class="card">🤝 <b>Skill Exchange</b><br>Teach and learn new skills.</div>
    <div class="card">📚 <b>Study Zone</b><br>Discover useful study descriptions and notes.</div>
    """, unsafe_allow_html=True)

    st.subheader("Latest Community Posts")

    if not posts.empty:
        for _, r in posts.head(3).iterrows():
            st.markdown(
                f"<div class='card'><h3>{r['title']}</h3>"
                f"<p>{r['content']}</p><small>By {r['name']}</small></div>",
                unsafe_allow_html=True
            )
    else:
        st.info("No posts available yet.")

# COMMUNITY
elif page == "💬 Community":

    st.title("💬 Student Community")
    st.write("Share your ideas with other students.")

    with st.form("post_form"):
        name = st.text_input("Your Name")
        category = st.selectbox(
            "Category",
            ["General", "Announcement", "Question", "Achievement", "Discussion"]
        )
        title = st.text_input("Post Title")
        content = st.text_area("Write Your Post")

        submit = st.form_submit_button("Share Post")

        if submit:
            if name.strip() and title.strip() and content.strip():
                save(
                    """INSERT INTO posts
                    (name, category, title, content, created)
                    VALUES (?, ?, ?, ?, ?)""",
                    (name, category, title, content, str(date.today()))
                )
                st.success("Post added successfully!")
            else:
                st.warning("Please fill all fields.")

    st.divider()
    st.subheader("Community Feed")

    posts = read("posts")

    if not posts.empty:
        for _, r in posts.iterrows():
            st.markdown(
                f"<div class='card'><h3>{r['title']}</h3>"
                f"<p>{r['content']}</p>"
                f"<small>{r['name']} | {r['category']} | {r['created']}</small></div>",
                unsafe_allow_html=True
            )
    else:
        st.info("No posts yet.")

# SKILL EXCHANGE
elif page == "🤝 Skill Exchange":

    st.title("🤝 Skill Exchange")
    st.write("Share your skills and learn from others.")

    with st.form("skill_form"):
        name = st.text_input("Student Name")
        skill = st.text_input("Skill Name")
        offering = st.selectbox(
            "I want to",
            ["Teaching", "Learning", "Both"]
        )
        contact = st.text_input("Contact Information")

        submit = st.form_submit_button("Add Skill")

        if submit:
            if name.strip() and skill.strip() and contact.strip():
                save(
                    """INSERT INTO skills
                    (name, skill, offering, contact, created)
                    VALUES (?, ?, ?, ?, ?)""",
                    (name, skill, offering, contact, str(date.today()))
                )
                st.success("Skill added successfully!")
            else:
                st.warning("Please fill all fields.")

    st.divider()
    st.subheader("Available Skills")

    skills = read("skills")

    if not skills.empty:
        for _, r in skills.iterrows():
            st.markdown(
                f"<div class='card'><h3>✨ {r['skill']}</h3>"
                f"<p>Student: {r['name']}</p>"
                f"<p>Purpose: {r['offering']}</p>"
                f"<p>Contact: {r['contact']}</p></div>",
                unsafe_allow_html=True
            )
    else:
        st.info("No skills added yet.")

# STUDY ZONE
elif page == "📚 Study Zone":

    st.title("📚 Study Zone")
    st.write("Share useful study materials and information.")

    with st.form("resource_form"):
        title = st.text_input("Resource Title")
        subject = st.text_input("Subject Name")
        semester = st.selectbox(
            "Semester", ["1", "2", "3", "4", "5", "6"]
        )
        description = st.text_area("Resource Description")

        submit = st.form_submit_button("Add Resource")

        if submit:
            if title.strip() and subject.strip() and description.strip():
                save(
                    """INSERT INTO resources
                    (title, subject, semester, link, created, description)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (title, subject, semester, "", str(date.today()), description)
                )
                st.success("Study resource added successfully!")
            else:
                st.warning("Please fill all fields.")

    st.divider()
    st.subheader("Available Study Resources")

    resources = read("resources")

    if not resources.empty:
        for _, r in resources.iterrows():
            desc = r["description"]
            if pd.isna(desc) or not str(desc).strip():
                desc = "No description available."

            st.markdown(
                f"<div class='card'><h3>📘 {r['title']}</h3>"
                f"<p><b>Subject:</b> {r['subject']}</p>"
                f"<p><b>Semester:</b> {r['semester']}</p>"
                f"<p>{desc}</p></div>",
                unsafe_allow_html=True
            )
    else:
        st.info("No study resources added yet.")

# LOST AND FOUND
elif page == "🔎 Lost & Found":

    st.title("🔎 Lost & Found")
    st.write("Report lost or found items on campus.")

    with st.form("lost_form"):
        name = st.text_input("Your Name")
        item_type = st.selectbox("Report Type", ["Lost", "Found"])
        item = st.text_input("Item Name")
        location = st.text_input("Location")
        contact = st.text_input("Contact Information")

        submit = st.form_submit_button("Submit Report")

        if submit:
            if name.strip() and item.strip() and location.strip() and contact.strip():
                save(
                    """INSERT INTO lost_items
                    (name, item, item_type, location, contact, created)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (name, item, item_type, location, contact, str(date.today()))
                )
                st.success("Report submitted successfully!")
            else:
                st.warning("Please fill all fields.")

    st.divider()
    st.subheader("Lost & Found Reports")

    items = read("lost_items")

    if not items.empty:
        for _, r in items.iterrows():
            st.markdown(
                f"<div class='card'><h3>{r['item_type']}: {r['item']}</h3>"
                f"<p>Reported by: {r['name']}</p>"
                f"<p>Location: {r['location']}</p>"
                f"<p>Contact: {r['contact']}</p></div>",
                unsafe_allow_html=True
            )
    else:
        st.info("No reports available.")

# CAMPUS EVENTS
elif page == "🎉 Campus Events":

    st.title("🎉 Campus Events")
    st.write("Create and explore campus events.")

    with st.form("event_form"):
        title = st.text_input("Event Name")
        event_date = st.date_input("Event Date", value=date.today())
        venue = st.text_input("Event Venue")
        description = st.text_area("Event Description")

        submit = st.form_submit_button("Create Event")

        if submit:
            if title.strip() and venue.strip() and description.strip():
                save(
                    """INSERT INTO events
                    (title, event_date, venue, description)
                    VALUES (?, ?, ?, ?)""",
                    (title, str(event_date), venue, description)
                )
                st.success("Event created successfully!")
            else:
                st.warning("Please fill all fields.")

    st.divider()
    st.subheader("Upcoming Events")

    events = read("events")

    if not events.empty:
        for _, r in events.iterrows():
            st.markdown(
                f"<div class='card'><h3>🎉 {r['title']}</h3>"
                f"<p>Date: {r['event_date']}</p>"
                f"<p>Venue: {r['venue']}</p>"
                f"<p>{r['description']}</p></div>",
                unsafe_allow_html=True
            )
    else:
        st.info("No events added yet.")

st.divider()
st.caption("🎓 CampusConnect | Connecting Students, Building Community")
