import requests

BASE_URL = "http://127.0.0.1:8000"

def register_user(username, password):
    response = requests.post(f"{BASE_URL}/auth/register", json={"username": username, "password": password})
    return response

def login_user(username, password):
    # OAuth2PasswordRequestForm uses form data, not JSON
    response = requests.post(f"{BASE_URL}/auth/login", data={"username": username, "password": password})
    return response

def get_tasks(token):
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/home", headers=headers)

def create_task(token, title, description, due_date):
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title, "description": description, "due_date": due_date}
    return requests.post(f"{BASE_URL}/tasks", json=payload, headers=headers)

def update_task_status(token, task_id, status):
    headers = {"Authorization": f"Bearer {token}"}
    return requests.patch(f"{BASE_URL}/tasks/{task_id}/status", json={"status": status}, headers=headers)

def delete_task(token, task_id):
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/tasks/{task_id}", headers=headers)

def get_archived_tasks(token):
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/tasks/archive", headers=headers)

def edit_task(token, task_id, title, description, due_date):
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "title": title,
        "description": description,
        "due_date": due_date
    }
    return requests.patch(f"{BASE_URL}/tasks/{task_id}", json=payload, headers=headers)