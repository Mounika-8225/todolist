import streamlit as st
from utils.helpers import init_page
from utils.auth import require_auth, render_sidebar, hash_password, is_password_strong, logout
from utils.database import load_json, save_json, USERS_FILE, TASKS_FILE

# Initialize page settings
init_page("SmartTodo - Profile", "👤")

# Route protection guard
require_auth()

# Render standard sidebar
render_sidebar()

st.markdown("<h1 style='margin-top:10px;'>👤 Profile Management</h1>", unsafe_allow_html=True)
st.write("")

# Gather user information
username = st.session_state.username
fullname = st.session_state.fullname
email = st.session_state.email
created_at = st.session_state.created_at

# Load user-specific tasks to compute statistics
all_tasks = load_json(TASKS_FILE)
user_tasks = [t for t in all_tasks if t.get("username") == username]
active_tasks = [t for t in user_tasks if not t.get("deleted_date")]
completed_tasks = [t for t in active_tasks if t.get("status") == "Completed"]
pending_tasks = [t for t in active_tasks if t.get("status") == "Pending"]

# Layout split: Account Info and Stats
col_info, col_stats = st.columns(2)

with col_info:
    st.markdown(
        f"<div style='background-color: #ffffff; padding: 25px; border-radius: 12px; border: 1px solid #e2e8f0; box-shadow: 0 1px 3px rgba(0,0,0,0.05);'>"
        f"<h3 style='margin-top: 0; color: #1e293b;'>📋 Account Details</h3>"
        f"<hr style='margin-top:10px; margin-bottom:15px; border-color:#f1f5f9;'/>"
        f"<p style='margin-bottom: 8px;'><b>Full Name:</b> {fullname}</p>"
        f"<p style='margin-bottom: 8px;'><b>Username:</b> @{username}</p>"
        f"<p style='margin-bottom: 8px;'><b>Email:</b> {email}</p>"
        f"<p style='margin-bottom: 0;'><b>Registered On:</b> {created_at}</p>"
        f"</div>",
        unsafe_allow_html=True
    )

with col_stats:
    st.markdown(
        f"<div style='background-color: #ffffff; padding: 25px; border-radius: 12px; border: 1px solid #e2e8f0; box-shadow: 0 1px 3px rgba(0,0,0,0.05);'>"
        f"<h3 style='margin-top: 0; color: #1e293b;'>📈 Workspace Statistics</h3>"
        f"<hr style='margin-top:10px; margin-bottom:15px; border-color:#f1f5f9;'/>"
        f"<p style='margin-bottom: 8px;'><b>Total Created Tasks:</b> {len(user_tasks)}</p>"
        f"<p style='margin-bottom: 8px;'><b>Active Tasks:</b> {len(active_tasks)}</p>"
        f"<p style='margin-bottom: 8px;'><b>Completed Tasks:</b> {len(completed_tasks)}</p>"
        f"<p style='margin-bottom: 0;'><b>Pending Tasks:</b> {len(pending_tasks)}</p>"
        f"</div>",
        unsafe_allow_html=True
    )

st.markdown("<hr style='margin: 30px 0;'/>", unsafe_allow_html=True)

# Layout for Password reset and Logout panel
col_pwd, col_session = st.columns([1.2, 1.0])

with col_pwd:
    st.markdown("### 🔑 Change Password")
    with st.form("change_password_form", clear_on_submit=True):
        current_pwd = st.text_input("Current Password", type="password", placeholder="Enter current password")
        new_pwd = st.text_input("New Password", type="password", placeholder="Enter new password")
        confirm_new_pwd = st.text_input("Confirm New Password", type="password", placeholder="Confirm new password")
        
        st.write("")
        submit_pwd = st.form_submit_button("Change Password", type="primary", use_container_width=True)
        
        if submit_pwd:
            if not current_pwd or not new_pwd or not confirm_new_pwd:
                st.error("⚠️ All password fields are required.")
            elif new_pwd != confirm_new_pwd:
                st.error("⚠️ New passwords do not match.")
            else:
                # Load users database to check credentials
                users = load_json(USERS_FILE)
                user_match = next((u for u in users if u.get("username") == username), None)
                
                if not user_match:
                    st.error("⚠️ User error. Please log in again.")
                elif user_match["password"] != hash_password(current_pwd):
                    st.error("⚠️ Incorrect current password.")
                else:
                    # Validate strong password constraints
                    is_strong, strength_msg = is_password_strong(new_pwd)
                    if not is_strong:
                        st.error(f"⚠️ {strength_msg}")
                    else:
                        # Success. Hash new password and save
                        user_match["password"] = hash_password(new_pwd)
                        save_json(USERS_FILE, users)
                        st.success("🎉 Password updated successfully!")

with col_session:
    st.markdown("### 🚪 Manage Session")
    st.markdown(
        f"<div style='background-color: #f8fafc; padding: 20px; border-radius: 8px; border: 1px solid #e2e8f0; margin-bottom: 20px;'>"
        f"<p style='margin: 0; color: #475569;'>You are logged in as <b>{fullname}</b>. Click below to sign out and clear cookies.</p>"
        f"</div>",
        unsafe_allow_html=True
    )
    if st.button("Sign Out of SmartTodo", key="profile_logout_btn", type="secondary", use_container_width=True):
        logout()
        st.success("Session closed.")
        st.rerun()
