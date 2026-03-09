import requests

BASE_URL = "http://backend:8000"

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

def completed_tasks(token):
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f'{BASE_URL}/tasks/archive',headers=headers)

def update_task_status(token, task_id, status):
    headers = {"Authorization": f"Bearer {token}"}
    return requests.patch(f"{BASE_URL}/tasks/{task_id}/status", json={"status": status}, headers=headers)

def create_task(token, title, description, due_date):
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title, "description": description, "due_date": due_date}
    return requests.post(f"{BASE_URL}/tasks", json=payload, headers=headers)

def delete_task(token, task_id):
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/tasks/{task_id}", headers=headers)

def rephrase_task(token, description):
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"description": description}
    try:
        response = requests.post(f"{BASE_URL}/tasks/rephrase", json=payload, headers=headers)
        if response.status_code == 200:
            # Extract the string from the dictionary
            return response.json().get("rephrased_text")
    except Exception as e:
        print(f"API Error: {e}")
    return None