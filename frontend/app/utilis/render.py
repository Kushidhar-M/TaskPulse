import streamlit as st
from datetime import datetime

from utilis.api_client import update_task_status,delete_task

def render_task(task :dict,token, active: bool= True):
    task_id = task.get('id')
    title = task.get('title')
    description = task.get('description')
    raw_due_date = task.get('due_date')
    formatted_due_date = None

    #format due_date
    if raw_due_date:
        try:
            dt_obj = datetime.fromisoformat(raw_due_date.replace('Z', '+00:00'))
            formatted_due_date = dt_obj.strftime("%b %d, %I:%M %p")
        except Exception:
            formatted_due_date = raw_due_date
    
    action_key = f"selected_action_{task_id}"
    if action_key not in st.session_state:
        st.session_state[action_key] = "⋮"


    with st.container(border=True):
        left,middle,right = st.columns([0.5,12,1.5],gap='small')

        if active:
            with left:
                checked = st.checkbox("",key=f"done_{task_id}")
                if checked:
                    update_task_status(token,task_id,status='completed')
                    st.rerun()

        with middle:
            st.write(f'**{title}**')
            if description:
                st.caption(description)
            if formatted_due_date:
                st.caption(f'Due:{formatted_due_date}')
        
        with right:
            selected = st.selectbox(
                "options",
                ["⋮","Delete"],
                key=action_key,
                label_visibility="collapsed"
            )

            # Trigger actions only if real option selected
            if selected == "Delete":
                delete_task(token, task_id)
                st.rerun()
            