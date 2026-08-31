import streamlit as st

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="ProTasker - Advanced To-Do App",
    page_icon="✨",
    layout="centered"
)

# --- CUSTOM CSS STYLING ---
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
    }
    .task-card {
        padding: 15px;
        border-radius: 10px;
        background-color: white;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        margin-bottom: 10px;
        border-left: 5px solid #4f46e5;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state for tasks
if "tasks" not in st.session_state:
    st.session_state.tasks = []

# --- APP HEADER ---
st.title("✨ ProTasker Dashboard")
st.markdown("Organize your workflow beautifully with priorities, status tracking, and categories.")
st.markdown("---")

# --- SIDEBAR: CONTROLS & FILTERS ---
st.sidebar.header("🎛️ Navigation & Filters")
search_query = st.sidebar.text_input("🔍 Search Tasks")
filter_status = st.sidebar.selectbox("Filter Status", ["All", "Active", "Completed"])
filter_category = st.sidebar.selectbox("Filter Category", ["All", "💼 Work", "🏠 Personal", "📚 Study", "💪 Fitness"])

st.sidebar.markdown("---")
if st.sidebar.button("🗑️ Clear Completed Tasks", use_container_width=True):
    st.session_state.tasks = [t for t in st.session_state.tasks if not t["completed"]]
    st.toast("Cleared all completed tasks!", icon="🧹")
    st.rerun()

# --- DASHBOARD METRICS ---
total_tasks = len(st.session_state.tasks)
completed_tasks = sum(1 for t in st.session_state.tasks if t["completed"])
pending_tasks = total_tasks - completed_tasks

col_m1, col_m2, col_m3 = st.columns(3)
col_m1.metric("📋 Total Tasks", total_tasks)
col_m2.metric("⏳ Pending", pending_tasks)
col_m3.metric("✅ Completed", completed_tasks)

if total_tasks > 0:
    st.progress(completed_tasks / total_tasks if total_tasks > 0 else 0)

st.markdown("---")

# --- CREATE: ADD TASK SECTION ---
with st.expander("➕ Click here to add a New Task", expanded=True):
    with st.form("add_form", clear_on_submit=True):
        new_task = st.text_input("Task Description", placeholder="e.g., Complete project report...")
        
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            category = st.selectbox("Category", ["💼 Work", "🏠 Personal", "📚 Study", "💪 Fitness"])
        with col_f2:
            priority = st.selectbox("Priority Level", ["🔴 High", "🟡 Medium", "🟢 Low"])
        
        submitted = st.form_submit_button("Add Task to List", use_container_width=True)
        
        if submitted:
            if new_task.strip():
                st.session_state.tasks.append({
                    "title": new_task.strip(),
                    "category": category,
                    "priority": priority,
                    "completed": False
                })
                st.toast(f"Added: '{new_task}' successfully!", icon="🚀")
                st.rerun()
            else:
                st.warning("Task description cannot be empty.")

st.markdown("### 📋 Your Tasks")

# --- FILTER & SEARCH LOGIC ---
filtered_tasks = []
for index, task in enumerate(st.session_state.tasks):
    # Search filter
    if search_query and search_query.lower() not in task["title"].lower():
        continue
    # Status filter
    if filter_status == "Active" and task["completed"]:
        continue
    if filter_status == "Completed" and not task["completed"]:
        continue
    # Category filter
    if filter_category != "All" and task["category"] != filter_category:
        continue
    filtered_tasks.append((index, task))

if not filtered_tasks:
    st.info("No tasks found matching your filters.")
else:
    for index, task in filtered_tasks:
        # Task container styling layout
        with st.container():
            col1, col2, col3, col4 = st.columns([0.08, 0.52, 0.2, 0.2])
            
            # Checkbox for completion
            with col1:
                is_checked = st.checkbox("", value=task["completed"], key=f"check_{index}")
                if is_checked != task["completed"]:
                    st.session_state.tasks[index]["completed"] = is_checked
                    st.rerun()
                    
            # Title & Metadata
            with col2:
                if task["completed"]:
                    st.markdown(f"~~{task['title']}~~")
                else:
                    st.markdown(f"**{task['title']}**")
                st.caption(f"{task['category']}  |  {task['priority']}")
                
            # Edit Button
            with col3:
                if st.button("✏️ Edit", key=f"edit_{index}", use_container_width=True):
                    st.session_state[f"editing_{index}"] = True

            # Delete Button
            with col4:
                if st.button("🗑️ Delete", key=f"delete_{index}", use_container_width=True):
                    st.session_state.tasks.pop(index)
                    st.toast("Task deleted!", icon="🗑️")
                    st.rerun()

            # Inline Edit Form Drawer
            if st.session_state.get(f"editing_{index}", False):
                with st.form(key=f"update_form_{index}"):
                    updated_val = st.text_input("Update Task Title", value=task["title"], key=f"text_{index}")
                    update_sub = st.form_submit_button("Save Changes")
                    if update_sub:
                        if updated_val.strip():
                            st.session_state.tasks[index]["title"] = updated_val.strip()
                            st.session_state[f"editing_{index}"] = False
                            st.toast("Task updated successfully!", icon="✅")
                            st.rerun()
                        else:
                            st.warning("Task text cannot be empty.")
            
            st.markdown("<hr style='margin:5px 0px; opacity:0.2;'>", unsafe_allow_html=True)