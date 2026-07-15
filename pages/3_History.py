import streamlit as st
from utils.helpers import init_page
from utils.auth import require_auth, render_sidebar
from utils.database import load_json, restore_task, delete_task, TASKS_FILE

# Initialize page settings
init_page("SmartTodo - History", "📜")

# Protect route from unauthorized users
require_auth()

# Render standard sidebar
render_sidebar()

st.markdown("<h1 style='margin-top:10px;'>📜 Task History</h1>", unsafe_allow_html=True)
st.markdown("Review soft-deleted tasks. You can restore them back to your active list or permanently erase them.")
st.write("")

# Load tasks
all_tasks = load_json(TASKS_FILE)
user_tasks = [t for t in all_tasks if t.get("username") == st.session_state.username]
deleted_tasks = [t for t in user_tasks if t.get("deleted_date") is not None]

if not deleted_tasks:
    st.info("📂 Your history is clean. No deleted tasks found.")
    st.stop()

# Search, Filter and Sorting controls
st.markdown("### 🔍 Search & Filter History")
search_term = st.text_input("Search History", placeholder="Type title or details to filter...")

col_cat, col_prio = st.columns(2)
with col_cat:
    filter_cat = st.selectbox("Category", ["All", "Personal", "Study", "Office", "Shopping", "Other"])
with col_prio:
    filter_prio = st.selectbox("Priority", ["All", "Low", "Medium", "High"])

st.markdown("---")

# Filter logic
filtered_deleted = []
for t in deleted_tasks:
    if search_term:
        term = search_term.lower()
        if term not in t.get("title", "").lower() and term not in t.get("description", "").lower():
            continue
    if filter_cat != "All" and t.get("category") != filter_cat:
        continue
    if filter_prio != "All" and t.get("priority") != filter_prio:
        continue
    filtered_deleted.append(t)

# Display list of soft-deleted tasks
st.markdown(f"### Deleted Tasks ({len(filtered_deleted)})")

# Keep track of which item is requesting permanent deletion verification
confirm_delete_id = st.session_state.get("confirm_delete_id")

if not filtered_deleted:
    st.info("No deleted tasks match your filter criteria.")
else:
    for task in filtered_deleted:
        t_id = task["task_id"]
        prio = task["priority"]
        category = task["category"]
        
        # Priority colors and classes
        priority_class = f"priority-{prio.lower()}"
        badge_prio = f"badge-{prio.lower()}"
        badge_cat = f"badge-{category.lower()}"
        
        date_info = f"📅 <b>Due:</b> {task['due_date']} | 🗓️ <b>Created:</b> {task['created_date'][:10]} | 🗑️ <b>Deleted:</b> {task['deleted_date'][:10]}"
        
        st.markdown(
            f"<div class='todo-card {priority_class}'>"
            f"  <div class='todo-card-title'>"
            f"    <span style='text-decoration: line-through; color: #94a3b8;'>{task['title']}</span>"
            f"    <div>"
            f"      <span class='custom-badge {badge_prio}'>{prio}</span>"
            f"      <span class='custom-badge {badge_cat}'>{category}</span>"
            f"    </div>"
            f"  </div>"
            f"  <div class='todo-card-desc' style='color: #94a3b8;'>{task['description'] if task['description'] else '<i>No description provided.</i>'}</div>"
            f"  <div class='todo-card-meta'>{date_info}</div>"
            f"</div>",
            unsafe_allow_html=True
        )
        
        # If this task was clicked for permanent delete, show confirm warning block
        if confirm_delete_id == t_id:
            st.warning(f"⚠️ Are you sure you want to permanently delete **'{task['title']}'**? This will remove it completely from the database.")
            yes_col, no_col, _ = st.columns([1.5, 1.5, 5])
            with yes_col:
                if st.button("🔥 Yes, Delete", key=f"yes_perm_{t_id}", use_container_width=True):
                    delete_task(t_id, permanent=True)
                    st.session_state["confirm_delete_id"] = None
                    st.success("Task permanently deleted.")
                    st.rerun()
            with no_col:
                if st.button("❌ Cancel", key=f"no_perm_{t_id}", use_container_width=True):
                    st.session_state["confirm_delete_id"] = None
                    st.rerun()
        else:
            # Action controls
            btn_col1, btn_col2, _ = st.columns([1.5, 2, 5.5])
            with btn_col1:
                if st.button("↩️ Restore Task", key=f"restore_{t_id}", use_container_width=True):
                    restore_task(t_id)
                    st.success("Task restored to active list!")
                    st.rerun()
            with btn_col2:
                if st.button("🔥 Permanent Delete", key=f"perm_del_{t_id}", use_container_width=True):
                    st.session_state["confirm_delete_id"] = t_id
                    st.rerun()
        
        st.write("")
