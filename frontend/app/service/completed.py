import streamlit as st

from utilis.api_client import completed_tasks
from utilis.render import render_task

def completed(token):
    st.subheader('Completed Tasks')
    st.write('----')

    response = completed_tasks(token)
    if response.status_code == 200:
        tasks = response.json()
        for task in tasks:
            render_task(task,token,active= False)