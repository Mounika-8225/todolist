import streamlit as st
import datetime
from utils.helpers import init_page
from utils.auth import require_auth, render_sidebar
from utils.database import load_json, save_task, update_task, delete_task, TASKS_FILE

# Initialize page configuration and theme styles
init_page("SmartTodo - Tasks", "📋")

# Route protection guard
require_auth()

# Draw sidebar navigation header and greeting
render_sidebar()

st.markdown("<h1 style='margin-top:10px;'>📋 Task Manager</h1>", unsafe_allow_html=True)
st.write("")

# Define column layout: Form on the left, list with filters on the right
col_form, col_list = st.columns([1.1, 2.0])

# --- LEFT COLUMN: Add / Edit Task Form ---
with col_form:
    editing_id = st.session_state.get("editing_task_id")
    
    if editing_id:
        # Load tasks and find the task being edited
        tasks_list = load_json(TASKS_FILE)
        edit_task = next((t for t in tasks_list if t.get("task_id") == editing_id), None)
        
        if not edit_task:
            st.session_state["editing_task_id"] = None
            st.rerun()
            
        st.markdown("### ✏️ Edit Task")
        with st.form("edit_task_form"):
            title = st.text_input("Task Title*", value=edit_task.get("title", ""))
            description = st.text_area("Description", value=edit_task.get("description", ""))
            
            prio_opts = ["Low", "Medium", "High"]
            priority = st.selectbox("Priority", prio_opts, index=prio_opts.index(edit_task.get("priority", "Low")))
            
            cat_opts = ["Personal", "Study", "Office", "Shopping", "Other"]
            category = st.selectbox("Category", cat_opts, index=cat_opts.index(edit_task.get("category", "Personal")))
            
            # Format due date safely
            try:
                due_date_parsed = datetime.datetime.strptime(edit_task.get("due_date"), "%Y-%m-%d").date()
            except Exception:
                due_date_parsed = datetime.date.today()
                
            due_date = st.date_input("Due Date", value=due_date_parsed)
            
            st.write("")
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                update_btn = st.form_submit_button("Update Task", type="primary", use_container_width=True)
            with btn_col2:
                cancel_btn = st.form_submit_button("Cancel", use_container_width=True)
                
            if update_btn:
                if not title.strip():
                    st.error("⚠️ Title cannot be empty.")
                else:
                    update_fields = {
                        "title": title.strip(),
                        "description": description.strip(),
                        "priority": priority,
                        "category": category,
                        "due_date": due_date.strftime("%Y-%m-%d")
                    }
                    update_task(editing_id, update_fields)
                    st.session_state["editing_task_id"] = None
                    st.success("Task updated successfully!")
                    st.rerun()
                    
            if cancel_btn:
                st.session_state["editing_task_id"] = None
                st.rerun()
    else:
        # Standard Add form
        st.markdown("### ➕ Add New Task")
        with st.form("add_task_form", clear_on_submit=True):
            title = st.text_input("Task Title*", placeholder="What needs to be done?")
            description = st.text_area("Description", placeholder="Details/notes (optional)...")
            
            priority = st.selectbox("Priority", ["Low", "Medium", "High"], index=0)
            category = st.selectbox("Category", ["Personal", "Study", "Office", "Shopping", "Other"], index=0)
            due_date = st.date_input("Due Date", value=datetime.date.today())
            
            st.write("")
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                save_btn = st.form_submit_button("Save Task", type="primary", use_container_width=True)
            with btn_col2:
                clear_btn = st.form_submit_button("Clear Form", use_container_width=True)
                
            if save_btn:
                if not title.strip():
                    st.error("⚠️ Title cannot be empty.")
                else:
                    from utils.helpers import generate_uuid, current_datetime
                    new_task = {
                        "task_id": generate_uuid(),
                        "username": st.session_state.username,
                        "title": title.strip(),
                        "description": description.strip(),
                        "priority": priority,
                        "category": category,
                        "status": "Pending",
                        "created_date": current_datetime(),
                        "due_date": due_date.strftime("%Y-%m-%d"),
                        "completed_date": None,
                        "deleted_date": None
                    }
                    save_task(new_task)
                    st.success("🎉 Task created successfully!")
                    st.rerun()

# --- RIGHT COLUMN: Search, Filter, Sort and Task Lists ---
with col_list:
    st.markdown("### 🔍 Filter & Sort")
    
    # Search input
    search_term = st.text_input("Search Tasks", placeholder="Type title or details to filter...")
    
    # Category, Priority and Status filters in one line
    f_col1, f_col2, f_col3 = st.columns(3)
    with f_col1:
        filter_cat = st.selectbox("Category", ["All", "Personal", "Study", "Office", "Shopping", "Other"])
    with f_col2:
        filter_prio = st.selectbox("Priority", ["All", "Low", "Medium", "High"])
    with f_col3:
        filter_status = st.selectbox("Status", ["All", "Pending", "Completed"])
        
    # Sort mechanisms
    s_col1, s_col2 = st.columns(2)
    with s_col1:
        sort_by = st.selectbox("Sort By", ["Due Date", "Priority", "Created Date"])
    with s_col2:
        sort_order = st.selectbox("Order", ["Ascending", "Descending"])
        
    st.markdown("---")
    
    # Load and filter tasks
    all_tasks = load_json(TASKS_FILE)
    user_tasks = [t for t in all_tasks if t.get("username") == st.session_state.username]
    active_tasks = [t for t in user_tasks if not t.get("deleted_date")]
    
    # Apply search and dropdown filters
    filtered_tasks = []
    for t in active_tasks:
        if search_term:
            term = search_term.lower()
            if term not in t.get("title", "").lower() and term not in t.get("description", "").lower():
                continue
        if filter_cat != "All" and t.get("category") != filter_cat:
            continue
        if filter_prio != "All" and t.get("priority") != filter_prio:
            continue
        if filter_status != "All" and t.get("status") != filter_status:
            continue
        filtered_tasks.append(t)
        
    # Apply sorting
    priority_weights = {"Low": 1, "Medium": 2, "High": 3}
    
    def get_sort_key(task):
        if sort_by == "Due Date":
            return task.get("due_date", "")
        elif sort_by == "Priority":
            return priority_weights.get(task.get("priority", "Low"), 1)
        else: # Created Date
            return task.get("created_date", "")
            
    is_reverse = (sort_order == "Descending")
    filtered_tasks = sorted(filtered_tasks, key=get_sort_key, reverse=is_reverse)
    
    # Render Tasks List
    st.markdown(f"### Tasks List ({len(filtered_tasks)})")
    
    if not filtered_tasks:
        st.info("No active tasks found matching the criteria.")
    else:
        for task in filtered_tasks:
            t_id = task["task_id"]
            prio = task["priority"]
            category = task["category"]
            status = task["status"]
            
            # CSS boundary class based on priority
            priority_class = f"priority-{prio.lower()}"
            badge_prio = f"badge-{prio.lower()}"
            badge_cat = f"badge-{category.lower()}"
            
            # Subtitle information string
            date_info = f"📅 <b>Due:</b> {task['due_date']} | 🗓️ <b>Created:</b> {task['created_date'][:10]}"
            if status == "Completed" and task.get("completed_date"):
                date_info += f" | ✅ <b>Completed:</b> {task['completed_date'][:10]}"
                
            # Render card using markdown block
            st.markdown(
                f"<div class='todo-card {priority_class}'>"
                f"  <div class='todo-card-title'>"
                f"    <span>{task['title']}</span>"
                f"    <div>"
                f"      <span class='custom-badge {badge_prio}'>{prio}</span>"
                f"      <span class='custom-badge {badge_cat}'>{category}</span>"
                f"    </div>"
                f"  </div>"
                f"  <div class='todo-card-desc'>{task['description'] if task['description'] else '<i>No description provided.</i>'}</div>"
                f"  <div class='todo-card-meta'>{date_info}</div>"
                f"</div>",
                unsafe_allow_html=True
            )
            
            # Task card control actions
            act_col1, act_col2, act_col3, _ = st.columns([1, 1, 1.2, 5])
            with act_col1:
                if st.button("✏️ Edit", key=f"edit_{t_id}", use_container_width=True):
                    st.session_state["editing_task_id"] = t_id
                    st.rerun()
                    
            with act_col2:
                if status == "Pending":
                    if st.button("✅ Done", key=f"done_{t_id}", use_container_width=True):
                        from utils.helpers import current_datetime
                        update_task(t_id, {"status": "Completed", "completed_date": current_datetime()})
                        st.success("Task completed!")
                        st.rerun()
                else:
                    if st.button("🕒 Undo", key=f"undo_{t_id}", use_container_width=True):
                        update_task(t_id, {"status": "Pending", "completed_date": None})
                        st.success("Reverted status to pending.")
                        st.rerun()
                        
            with act_col3:
                if st.button("🗑️ Delete", key=f"delete_{t_id}", use_container_width=True):
                    delete_task(t_id, permanent=False)
                    st.success("Task moved to history!")
                    st.rerun()
            st.write("")
