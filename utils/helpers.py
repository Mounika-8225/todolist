import uuid
import datetime
import os
import streamlit as st

def generate_uuid():
    """Generate a unique string identifier for tasks."""
    return str(uuid.uuid4())

def current_date():
    """Return the current date in YYYY-MM-DD format."""
    return datetime.date.today().strftime("%Y-%m-%d")

def current_datetime():
    """Return the current date and time in YYYY-MM-DD HH:MM:SS format."""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def load_custom_css():
    """Load the custom CSS stylesheet and inject it into the page."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    css_path = os.path.join(base_dir, "assets", "style.css")
    if os.path.exists(css_path):
        try:
            with open(css_path, "r", encoding="utf-8") as f:
                css_content = f.read()
            st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
        except Exception:
            pass

def init_page(page_title="SmartTodo", page_icon="✅"):
    """Initialize the page layout, title, icon and inject styling."""
    try:
        st.set_page_config(
            page_title=page_title,
            page_icon=page_icon,
            layout="wide",
            initial_sidebar_state="expanded"
        )
    except st.errors.StreamlitAPIException:
        # st.set_page_config can only be called once, ignore if already set
        pass
    load_custom_css()
