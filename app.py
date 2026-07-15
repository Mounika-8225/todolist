import streamlit as st
from utils.helpers import init_page
from utils.auth import render_sidebar, login, register
from utils.database import create_database, load_json, TASKS_FILE

# Initialize page configuration and theme styles
init_page("SmartTodo - Home", "🎯")

# Auto-initialize database on startup
create_database()

# Render standard sidebar navigation header and greeting
render_sidebar()

# Handle routing based on session login state
if not st.session_state.get("logged_in"):
    st.markdown(
        "<div style='text-align: center; margin-top: 40px; margin-bottom: 20px;'>"
        "<h1 style='color: #4f46e5; font-size: 2.8rem; font-weight: 800; margin-bottom: 8px;'>🎯 SmartTodo Manager</h1>"
        "<p style='color: #64748b; font-size: 1.15rem; max-width: 600px; margin: 0 auto; line-height: 1.6;'>"
        "Organize, analyze, and supercharge your productivity with our modern offline task planner."
        "</p>"
        "</div>", 
        unsafe_allow_html=True
    )
    
    # Outer layout container for login/register cards
    _, col_center, _ = st.columns([1, 1.8, 1])
    with col_center:
        tab_login, tab_register = st.tabs(["🔑 Sign In", "📝 Create Account"])
        
        with tab_login:
            st.markdown("<p style='color: #475569; margin-bottom: 20px;'>Enter your credentials below to log in.</p>", unsafe_allow_html=True)
            with st.form("login_form", clear_on_submit=False):
                username = st.text_input("Username", placeholder="e.g. johndoe", key="login_username").strip()
                password = st.text_input("Password", type="password", placeholder="••••••••", key="login_password")
                remember = st.checkbox("Remember session state", value=True)
                
                st.write("")
                submit_login = st.form_submit_button("Sign In", type="primary", use_container_width=True)
                
                if submit_login:
                    success, message = login(username, password)
                    if success:
                        st.success(message)
                        st.balloons()
                        st.rerun()
                    else:
                        st.error(message)
                        
        with tab_register:
            st.markdown("<p style='color: #475569; margin-bottom: 20px;'>Fill out the form below to create your account.</p>", unsafe_allow_html=True)
            with st.form("register_form", clear_on_submit=False):
                fullname = st.text_input("Full Name", placeholder="e.g. John Doe", key="reg_fullname")
                reg_username = st.text_input("Username", placeholder="e.g. johndoe", key="reg_username").strip()
                email = st.text_input("Email Address", placeholder="e.g. john@example.com", key="reg_email").strip()
                reg_password = st.text_input("Password", type="password", placeholder="••••••••", key="reg_password", 
                                             help="Min 8 characters. Must contain an uppercase, lowercase, number, and special character.")
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="••••••••", key="reg_confirm_password")
                
                st.write("")
                submit_register = st.form_submit_button("Register Account", type="primary", use_container_width=True)
                
                if submit_register:
                    success, message = register(fullname, reg_username, email, reg_password, confirm_password)
                    if success:
                        st.success(message)
                    else:
                        st.error(message)

else:
    # Logged in landing screen
    st.markdown(
        f"<div style='margin-top: 20px;'>"
        f"<h1>👋 Welcome back, {st.session_state.fullname}!</h1>"
        f"<p style='color: #64748b; font-size: 1.1rem;'>Here is a snapshot of your current tasks. Select a page from the sidebar to begin.</p>"
        f"</div>", 
        unsafe_allow_html=True
    )
    
    # Load tasks and compile summary stats
    all_tasks = load_json(TASKS_FILE)
    user_tasks = [t for t in all_tasks if t.get("username") == st.session_state.username]
    
    active_tasks = [t for t in user_tasks if not t.get("deleted_date")]
    completed = [t for t in active_tasks if t.get("status") == "Completed"]
    pending = [t for t in active_tasks if t.get("status") == "Pending"]
    deleted = [t for t in user_tasks if t.get("deleted_date")]
    
    st.write("")
    
    # Draw summary metric cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(label="Total Active Tasks", value=len(active_tasks))
    with col2:
        st.metric(label="Pending Tasks", value=len(pending))
    with col3:
        st.metric(label="Completed Tasks", value=len(completed))
    with col4:
        rate = (len(completed) / len(active_tasks) * 100) if active_tasks else 0.0
        st.metric(label="Completion Rate", value=f"{rate:.1f}%")
        
    st.markdown("<hr style='margin: 30px 0;'/>", unsafe_allow_html=True)
    
    col_left, col_right = st.columns([2, 1])
    with col_left:
        st.markdown("### 🧭 Navigation Guide")
        st.markdown("""
        Unlock full functionality using the menu in the **left sidebar**:
        
        * 📊 **Dashboard**: Visualize completion distributions, tasks sorted by categories/priorities, and monthly performance.
        * 📋 **Tasks**: Manage active todos, filter by categories, complete or soft-delete them.
        * 📜 **History**: Retrieve soft-deleted tasks or permanently wipe them out.
        * 👤 **Profile**: Modify credentials, see account timestamps, and review global metrics.
        """)
        
    with col_right:
        st.markdown("### ⚡ Quick Tip")
        st.info("💡 Keep your tasks updated regularly! Use the **Tasks** page to add items, set deadlines, and mark them completed as you work.")
