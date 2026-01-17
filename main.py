import streamlit as st
from datetime import datetime
import timeago
from streamlit_server_state import server_state, server_state_lock

# --- PAGE CONFIG ---
st.set_page_config(page_title="PM Modi Live", layout="centered")

# --- GLOBAL DATABASE (Shared by all users) ---
with server_state_lock["news_list"]:
    if "news_list" not in server_state:
        server_state.news_list = []

# --- ADMIN AUTH ---
password = st.sidebar.text_input("Admin Key", type="password")
is_admin = (password == "kanchi2026")

# --- ADMIN PANEL ---
if is_admin:
    st.sidebar.success("Admin Mode: Active")
    with st.sidebar.expander("📢 Post New Update"):
        title = st.text_input("Headline")
        img_file = st.file_uploader("Upload Image", type=['jpg', 'png'])

        if st.button("Broadcast Update"):
            with server_state_lock["news_list"]:
                new_entry = {
                    "title": title,
                    "image": img_file.getvalue() if img_file else None,  # Store image bytes
                    "time": datetime.now()
                }
                server_state.news_list.insert(0, new_entry)
            st.rerun()

# --- THE LIVE FEED (Visible to Everyone) ---
st.title("🚩 PM Modi Live Feed")

# Display the shared news
for i, post in enumerate(server_state.news_list):
    now = datetime.now()
    relative_time = timeago.format(post["time"], now)

    with st.container(border=True):
        st.write(f"🔴 LIVE • {relative_time}")
        st.subheader(post["title"])
        if post["image"]:
            st.image(post["image"])

        if is_admin:
            if st.sidebar.button(f"🗑️ Delete Post {i}"):
                with server_state_lock["news_list"]:
                    server_state.news_list.pop(i)
                st.rerun()