import streamlit as st
from datetime import datetime

from utilis.api_client import update_task_status

def render_task(task :dict,token, active: bool= True):
    task_id = task.get('id')
    title = task.get('title')
    description = task.get('description')
    due_date = task.get('due_date')

    #format due_date
    if due_date:
        try:
            dt = datetime.fromisoformat(due_date)
            due_date = dt.strftime("%b %d, %I:%M %p")
        except Exception:
            pass

    with st.container(border=True):
        left,middle= st.columns([1,12],gap='small')

        if active:
            with left:
                checked = st.checkbox("",key=f"done_{task_id}")
                if checked:
                    result = update_task_status(token,task_id,status='completed')
                    st.rerun()

        with middle:
            st.write(f'**{title}**')
            if description:
                st.caption(description)
            if due_date:
                st.caption(f'Due:{due_date}')
