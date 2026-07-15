import streamlit as st
import pandas as pd
import plotly.express as px
from utils.helpers import init_page
from utils.auth import require_auth, render_sidebar
from utils.database import load_json, TASKS_FILE

# Initialize page settings
init_page("SmartTodo - Dashboard", "📊")

# Route protection guard
require_auth()

# Draw standard sidebar
render_sidebar()

st.markdown("<h1 style='margin-top:10px;'>📊 Analytics Dashboard</h1>", unsafe_allow_html=True)
st.markdown("Track and visualize your productivity statistics, task breakdowns, and category frequencies.")
st.write("")

# Load tasks database
all_tasks = load_json(TASKS_FILE)
username = st.session_state.username
user_tasks = [t for t in all_tasks if t.get("username") == username]

if not user_tasks:
    st.info("💡 You have no tasks yet. Get started by adding a task on the **Tasks** page!")
    st.stop()

# Convert user tasks to DataFrame
df = pd.DataFrame(user_tasks)

# Coerce dates for correct time calculations and plotting
df['created_date'] = pd.to_datetime(df['created_date'], errors='coerce')
df['completed_date'] = pd.to_datetime(df['completed_date'], errors='coerce')
df['deleted_date'] = pd.to_datetime(df['deleted_date'], errors='coerce')

# Split deleted and active tasks
df['is_deleted'] = df['deleted_date'].notna()
df_active = df[~df['is_deleted']].copy()
df_deleted = df[df['is_deleted']].copy()

# Compute summary stats
total_active = len(df_active)
total_deleted = len(df_deleted)
total_completed = len(df_active[df_active['status'] == 'Completed'])
total_pending = len(df_active[df_active['status'] == 'Pending'])
completion_rate = (total_completed / total_active * 100) if total_active > 0 else 0.0

# Render visual metrics grid
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric(label="Active Tasks", value=total_active)
with col2:
    st.metric(label="Completed Tasks", value=total_completed)
with col3:
    st.metric(label="Pending Tasks", value=total_pending)
with col4:
    st.metric(label="Deleted Tasks", value=total_deleted)
with col5:
    st.metric(label="Completion Rate", value=f"{completion_rate:.1f}%")

st.write("")
st.markdown("### 📈 Overall Completion Progress")
st.progress(completion_rate / 100.0)
st.write("")

if total_active == 0:
    st.warning("⚠️ You have no active tasks currently. Create tasks in the **Tasks** page to populate graphs.")
else:
    # 2x2 Plotly layouts
    row1_col1, row1_col2 = st.columns(2)
    
    with row1_col1:
        st.markdown("#### Task Status Distribution")
        status_counts = df_active['status'].value_counts().reset_index()
        status_counts.columns = ['Status', 'Count']
        fig_status = px.pie(
            status_counts,
            values='Count',
            names='Status',
            color='Status',
            color_discrete_map={'Completed': '#10b981', 'Pending': '#f59e0b'},
            hole=0.45
        )
        fig_status.update_layout(margin=dict(t=15, b=15, l=15, r=15), height=280)
        st.plotly_chart(fig_status, use_container_width=True)
        
    with row1_col2:
        st.markdown("#### Tasks by Priority")
        priority_order = ['Low', 'Medium', 'High']
        priority_counts = df_active['priority'].value_counts().reindex(priority_order, fill_value=0).reset_index()
        priority_counts.columns = ['Priority', 'Count']
        fig_prio = px.bar(
            priority_counts,
            x='Priority',
            y='Count',
            color='Priority',
            color_discrete_map={'Low': '#10b981', 'Medium': '#f59e0b', 'High': '#ef4444'},
            category_orders={'Priority': priority_order}
        )
        fig_prio.update_layout(margin=dict(t=15, b=15, l=15, r=15), height=280, showlegend=False)
        st.plotly_chart(fig_prio, use_container_width=True)

    st.write("")
    row2_col1, row2_col2 = st.columns(2)
    
    with row2_col1:
        st.markdown("#### Tasks by Category")
        cat_counts = df_active['category'].value_counts().reset_index()
        cat_counts.columns = ['Category', 'Count']
        fig_cat = px.bar(
            cat_counts,
            x='Count',
            y='Category',
            orientation='h',
            color='Category',
            color_discrete_sequence=px.colors.qualitative.Safe
        )
        fig_cat.update_layout(margin=dict(t=15, b=15, l=15, r=15), height=280, showlegend=False)
        st.plotly_chart(fig_cat, use_container_width=True)
        
    with row2_col2:
        st.markdown("#### Monthly Creation Timeline")
        df_active['created_month'] = df_active['created_date'].dt.strftime('%Y-%m')
        monthly_counts = df_active.dropna(subset=['created_month'])['created_month'].value_counts().sort_index().reset_index()
        monthly_counts.columns = ['Month', 'Tasks Created']
        if monthly_counts.empty:
            st.info("Insufficient creation dates to plot line chart.")
        else:
            fig_line = px.line(
                monthly_counts,
                x='Month',
                y='Tasks Created',
                markers=True
            )
            fig_line.update_traces(line_color='#6366F1', marker=dict(size=8))
            fig_line.update_layout(margin=dict(t=15, b=15, l=15, r=15), height=280)
            st.plotly_chart(fig_line, use_container_width=True)

# Footer Deadlines and Activity log sections
st.markdown("<hr style='margin: 35px 0;'/>", unsafe_allow_html=True)
col_left, col_right = st.columns(2)

with col_left:
    st.markdown("### ⏰ Upcoming Deadlines (Pending)")
    df_pending = df_active[df_active['status'] == 'Pending'].copy()
    if df_pending.empty:
        st.success("🎉 You're all caught up! No pending tasks.")
    else:
        df_pending['due_date_parsed'] = pd.to_datetime(df_pending['due_date'], errors='coerce')
        df_pending = df_pending.sort_values('due_date_parsed')
        for _, row in df_pending.head(5).iterrows():
            due = row['due_date']
            title = row['title']
            prio = row['priority']
            category = row['category']
            
            prio_color = "#ef4444" if prio == "High" else ("#f59e0b" if prio == "Medium" else "#10b981")
            
            st.markdown(
                f"<div style='padding: 12px; border-radius: 8px; background-color: #ffffff; border: 1px solid #e2e8f0; border-left: 5px solid {prio_color}; margin-bottom: 10px;'>"
                f"<div style='font-weight:600; display:flex; justify-content:space-between;'>"
                f"<span>{title}</span>"
                f"<span style='color: #ef4444; font-size: 0.85rem; font-weight:700;'>Due: {due}</span>"
                f"</div>"
                f"<div style='font-size:0.8rem; color:#64748b; margin-top:5px;'>"
                f"Category: {category} | Priority: <span style='color:{prio_color}; font-weight:700;'>{prio}</span>"
                f"</div>"
                f"</div>",
                unsafe_allow_html=True
            )

with col_right:
    st.markdown("### 📝 Recent Activity")
    activities = []
    for _, row in df.iterrows():
        title = row['title']
        
        # Created log
        if pd.notna(row['created_date']):
            activities.append({
                'time': row['created_date'],
                'message': f"➕ Created Task: **{title}**",
            })
        # Completed log
        if row['status'] == 'Completed' and pd.notna(row['completed_date']):
            activities.append({
                'time': row['completed_date'],
                'message': f"✅ Completed Task: **{title}**",
            })
        # Deleted log
        if pd.notna(row['deleted_date']):
            activities.append({
                'time': row['deleted_date'],
                'message': f"🗑️ Soft-deleted Task: **{title}**",
            })
            
    if not activities:
        st.write("No recent activities tracked yet.")
    else:
        activities = sorted(activities, key=lambda x: x['time'], reverse=True)
        for act in activities[:5]:
            time_str = act['time'].strftime('%Y-%m-%d %H:%M')
            st.markdown(
                f"<div style='margin-bottom: 8px; font-size: 0.875rem; padding-bottom: 6px; border-bottom: 1px dashed #f1f5f9;'>"
                f"<span style='color: #94a3b8; font-weight:500;'>[{time_str}]</span> {act['message']}"
                f"</div>",
                unsafe_allow_html=True
            )
