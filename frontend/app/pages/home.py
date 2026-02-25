import streamlit as st

from api_client import get_tasks
from utilis.render import render_task

def home(token):
    st.subheader('Active tasks')
    st.write('----')

    response = get_tasks(token)
    if response.status_code == 200:
        tasks = response.json()
        for task in tasks:
            render_task(task,token,active=True)
