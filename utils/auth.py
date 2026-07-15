import hashlib
import re
import streamlit as st
from utils.database import find_user, find_user_by_email, save_user
from utils.helpers import current_datetime

def hash_password(password):
    """Hash password using hashlib.sha256."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def is_password_strong(password):
    """Verify if a password meets strength requirements."""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one digit."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Password must contain at least one special character."
    return True, "Strong password."

def register(fullname, username, email, password, confirm_password):
    """Validate, hash, and register a new user in the database."""
    if not fullname.strip() or not username.strip() or not email.strip() or not password or not confirm_password:
        return False, "All fields are required."
    
    if password != confirm_password:
        return False, "Passwords do not match."
    
    # Validation checks
    if find_user(username):
        return False, "Username is already taken."
        
    if find_user_by_email(email):
        return False, "Email is already registered."
        
    strong, msg = is_password_strong(password)
    if not strong:
        return False, msg
        
    # Create user dictionary
    user_data = {
        "fullname": fullname.strip(),
        "username": username.strip().lower(),
        "email": email.strip().lower(),
        "password": hash_password(password),
        "created_at": current_datetime()
    }
    
    if save_user(user_data):
        return True, "Registration successful! You can now log in."
    else:
        return False, "Database save error. Please try again."

def login(username, password):
    """Validate credentials and initiate user session."""
    if not username.strip() or not password:
        return False, "Please enter both username and password."
        
    user = find_user(username.strip().lower())
    if not user:
        return False, "Invalid username or password."
        
    if user["password"] == hash_password(password):
        st.session_state["logged_in"] = True
        st.session_state["username"] = user["username"]
        st.session_state["fullname"] = user["fullname"]
        st.session_state["email"] = user["email"]
        st.session_state["created_at"] = user["created_at"]
        return True, "Login successful!"
    else:
        return False, "Invalid username or password."

def logout():
    """Clear authorization state from session_state."""
    keys_to_clear = ["logged_in", "username", "fullname", "email", "created_at"]
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]

def require_auth():
    """Route guard ensuring current page is only accessible when logged in."""
    if "logged_in" not in st.session_state or not st.session_state["logged_in"]:
        st.warning("🔒 Access Denied. Please login first.")
        st.info("Redirecting or select 'app' (Home) in the sidebar to authenticate.")
        st.stop()

def render_sidebar():
    """Render a standard sidebar with title, logo, greeting and logout button."""
    with st.sidebar:
        st.markdown(
            "<div style='text-align: center; margin-bottom: 20px;'>"
            "<span style='font-size: 3rem;'>🎯</span>"
            "<h2 style='color: white; margin-top: 10px; font-weight: 700;'>SmartTodo</h2>"
            "</div>",
            unsafe_allow_html=True
        )
        if st.session_state.get("logged_in"):
            st.markdown(
                f"<div style='background-color: rgba(255,255,255,0.1); padding: 12px; border-radius: 8px; margin-bottom: 20px;'>"
                f"<p style='margin: 0; font-size: 0.85rem; color: #c7d2fe;'>Logged in as</p>"
                f"<h4 style='margin: 0; color: white;'>{st.session_state.get('fullname')}</h4>"
                f"<p style='margin: 0; font-size: 0.8rem; color: #a5b4fc;'>@{st.session_state.get('username')}</p>"
                f"</div>",
                unsafe_allow_html=True
            )
            st.write("")
            if st.button("🚪 Logout", key="sidebar_logout_btn", use_container_width=True):
                logout()
                st.success("Logged out successfully.")
                st.rerun()
        else:
            st.info("Please log in or register.")
