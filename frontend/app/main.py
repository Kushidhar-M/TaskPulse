import streamlit as st
from datetime import datetime,time,date

from utilis.api_client import (
    register_user,login_user,
    get_tasks,completed_tasks,
    update_task_status,create_task,delete_task,rephrase_task
)

if 'message' not in st.session_state:
    st.session_state['message'] = None

if 'token' not in st.session_state:
    st.session_state['token'] = None

if 'auth' not in st.session_state:
    st.session_state['auth'] = 'login'

if 'show_modal' not in st.session_state:
    st.session_state.show_modal = False
    
if 'rephrased_desc' not in st.session_state:
    st.session_state.rephrased_desc = ""

def handle_rephrase():
    current_text = st.session_state.task_desc_input
    if current_text:
        with st.spinner("Rephrasing..."):
            new_text = rephrase_task(st.session_state.token, current_text)
            if new_text:
                st.session_state.rephrased_desc= new_text

### Helper: Task Card UI
def render_task(task,is_home=True):
    col1,col2,col3 = st.columns([0.1,0.7,0.2])

    with col1:
        if is_home:
            #checkbox 
            if st.checkbox(
                'Done',
                key=f'Check_{task["id"]}',
                label_visibility='collapsed'
            ):
                update_task_status(st.session_state.token, task['id'],'completed')
                st.rerun()

    with col2:
        st.markdown(f"**{task['title']}**")
        if task.get('description'):
            st.caption(f"{task['description']}")
        raw_date =task.get('due_date')
        if raw_date:
            try:
                dt_obj = datetime.fromisoformat(raw_date)
                formatted_dt = dt_obj.strftime("%b %d, %Y . %I:%M %p")

                st.caption(formatted_dt)
            except:
                st.caption(f'{raw_date}')
    
    with col3:
        if st.button('delete',key=f"del_{task['id']}"):
            delete_task(st.session_state.token,task['id'])
            st.rerun()
    st.divider()

#---Auth logic ---
if not st.session_state.token:
    st.title('TaskPulse')
    st.write('Your minimalist workspace. Please login to continue.')

    with st.sidebar:
        st.title('TaskPulse Login/Register')
        if st.session_state.auth =='login':
            st.subheader('Login')
            if st.session_state.message:
                st.success(st.session_state.message)
                st.session_state.message = None

            username= st.text_input('Username')
            password= st.text_input('password',type='password')
            if st.button("Login",use_container_width=True,type='primary'):
                response = login_user(username,password)
                if response.status_code == 200:
                    st.session_state.token = response.json().get('access_token')
                    st.rerun()
                else:
                    st.error('Invalid credentials')
            st.write('----')
            st.caption("Don't have an account?")
            if st.button('Register here'):
                st.session_state.auth = 'register'
                st.rerun()
        else:
            st.subheader('Register')
            username= st.text_input('Enter Username')
            password= st.text_input('Enter password',type='password')

            if st.button('Create',use_container_width=True,type='primary'):
                response=register_user(username,password)
                if response.status_code == 200:
                    st.session_state.message = "Account successfully created! Please login."
                    st.session_state.auth = 'login'
                    st.rerun()
                else:
                    error_msg = response.json().get('detail','Error creating account')
                    st.error(error_msg)
            st.write('----')
            if st.button('Back to login'):
                st.session_state.auth = 'login'
                st.rerun()

#Main application logic
else:
    head_col1,head_col2 = st.columns([0.8,0.2])
    with head_col1:
        st.title('Workspace')
    with head_col2:
        if st.button("➕New",type='primary',use_container_width=True):
            st.session_state.show_modal = True
        
    #sidebar navigation
    with st.sidebar:
        st.title('TaskPulse')
        st.caption('Minimalist workspace')
        st.write('---')
        page = st.radio(
            "Navigation",
            ['Home','Completed'],
            label_visibility='collapsed'
        )
        st.write('----')
        if st.button("Logout"):
            st.session_state.token = None
            st.rerun()
        
    if st.session_state.show_modal:
        with st.expander('Create New Task',expanded=True):
            title = st.text_input('Task title')

            desc_col1, desc_col2 = st.columns([0.8, 0.2])
            with desc_col1:
                # Use session state to allow the rephrase button to update this field
                new_desc = st.text_area("Description", value=st.session_state.rephrased_desc)
            with desc_col2:
                st.write(" ") # Padding
                if st.button("✨ Rephrase", disabled=not new_desc):
                    improved = rephrase_task(st.session_state.token, new_desc)
                    if improved:
                        st.session_state.rephrased_desc = improved
                        st.rerun()

            add_due_date = st.toggle("Add Due Date?")
            due_timestamp= None

            if add_due_date:
                d_col1, d_col2 = st.columns(2)
                with d_col1:
                    d = st.date_input("Date", min_value=date.today())
                with d_col2:
                    t = st.time_input("Time", value=time(12, 0))
                
                combined_dt = datetime.combine(d, t)
                due_timestamp = combined_dt.isoformat()

            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                if st.button("Create", type="primary", use_container_width=True):
                    create_task(st.session_state.token,title, new_desc,due_timestamp)
                    st.session_state.show_modal = False
                    st.session_state.rephrased_desc = ""
                    st.rerun()
            with btn_col2:
                if st.button("Cancel", use_container_width=True):
                    st.session_state.show_modal = False
                    st.session_state.rephrased_desc = ""
                    st.rerun()
    if page == 'Home':
        st.subheader("Active Tasks")
        response = get_tasks(st.session_state.token)
        if response.status_code == 200:
            tasks = response.json()
            if not tasks: st.info("No active tasks. Time to relax!")
            for task in tasks:
                render_task(task, is_home=True)
    
    else: # Completed Page
        st.subheader("Archive")
        response = completed_tasks(st.session_state.token)
        if response.status_code == 200:
            tasks = response.json()
            if not tasks: st.info("Nothing archived yet.")
            for task in tasks:
                render_task(task, is_home=False)
            