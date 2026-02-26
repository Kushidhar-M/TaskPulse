import streamlit as st 

from utilis.api_client import register_user,login_user
from service.home import home
from service.completed import completed

#----INIT----
if 'token' not in st.session_state:
    st.session_state['token'] = None 

if 'auth' not in st.session_state:
    st.session_state['auth'] = 'login'

if not st.session_state.token: 
    st.title('TaskPulse')
    st.write('Your minimalist workspace. Please login to continue.')

    with st.sidebar:
        st.title("TaskPulse Login/Register")
        if st.session_state.auth =='login':
            st.subheader('Login')
            username= st.text_input("Username")
            pwd = st.text_input("Password", type='password')
            if st.button('Login',use_container_width=True,type='primary'):
                response =  login_user(username,pwd)
                if response.status_code ==200:
                    st.session_state.token = response.json().get('access_token')
                    st.rerun()
                else:
                    st.error('Invalid Credentials')
            
            st.write('---')
            st.caption("Don't have an account?")
            if st.button('Register Here'):
                st.session_state.auth = 'register'
                st.rerun()
        
        else:
            st.subheader('Register')
            username = st.text_input("Enter a Username")
            password = st.text_input('password',type='password')

            if st.button("Create",use_container_width=True, type='primary'):
                response =register_user(username,password)
                if response.status_code ==200:
                    st.success('Account successfully Created')
                    st.session_state.auth = 'login'
                    st.rerun()
                else:
                    error_msg = response.json().get('detail','Error creating account')
                    st.error(error_msg)
            
            st.write('----')
            if st.button("Back to login"):
                st.session_state.auth = 'login'
                st.rerun()

else:
    #user logged in
    st.title('Workspace')

    with st.sidebar:
        st.title('TaskPulse')
        st.caption('Minimalist workspace')
       
        page = st.radio(
            "Navigation",
            ['Home','Completed'],
            index=0,
            label_visibility='collapsed'
        )

    if page == 'Home':
        home(st.session_state.token)
    elif page == 'Completed':
        completed(st.session_state.token)