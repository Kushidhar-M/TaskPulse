import streamlit as st
from datetime import datetime

from utilis.api_client import get_tasks,create_task
from utilis.render import render_task

def home(token):
    col1,col2 =st.columns([6,1])

    with col1:
        st.subheader('Active tasks')
    
    with col2:
        if st.button("➕new", use_container_width=True):
            st.session_state.show_create_form = True

    st.write('----')

    if "show_create_form" not in st.session_state:
        st.session_state.show_create_form = False

    if "add_due_date" not in st.session_state:
        st.session_state.add_due_date = False
    
    #Create task form
    if st.session_state.show_create_form:
        with st.container(border =True):
            st.session_state.add_due_date = st.checkbox(
                "Add due date",
                value=st.session_state.add_due_date,
                key="due_checkbox"
        )

            with st.form('create_task_form'):
                title = st.text_input('Title')
                description = st.text_area('Description')

                due_date = None
                due_time = None

                if st.session_state.add_due_date:
                    due_date = st.date_input("Due date")
                    due_time = st.time_input("Time")
                    
                col_submit, col_cancel = st.columns(2)

                with col_submit:
                    submitted = st.form_submit_button("Create")

                with col_cancel:
                    cancelled = st.form_submit_button("Cancel")

            if cancelled:
                st.session_state.show_create_form = False
                st.rerun()

            if submitted:
                if not title.strip():
                    st.warning("Task title is required")
                else:
                    due_datetime = None

                    if st.session_state.add_due_date and due_date and due_time:
                        due_datetime = datetime.combine(due_date, due_time)
                    
                    formatted_due_date = (
                due_datetime.isoformat()
                if isinstance(due_datetime, datetime)
                else None
            )

                    create_task(
                        token=token,
                        title=title,
                        description=description,
                        due_date=formatted_due_date
                    )

                    st.success("Task created successfully ✅")

                    # Close form after successful creation
                    st.session_state.show_create_form = False
                    st.rerun()


     ####   
    response = get_tasks(token)
    if response.status_code == 200:
        tasks = response.json()
        for task in tasks:
            render_task(task,token,active=True)
