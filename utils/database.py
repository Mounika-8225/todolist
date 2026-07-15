import os
import json
from json.decoder import JSONDecodeError

# Resolve absolute paths to prevent any working directory discrepancies
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(BASE_DIR, "database")
USERS_FILE = os.path.join(DB_DIR, "users.json")
TASKS_FILE = os.path.join(DB_DIR, "tasks.json")

def create_database():
    """Create database folder and empty JSON files if they don't exist."""
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
        
    for file_path in [USERS_FILE, TASKS_FILE]:
        if not os.path.exists(file_path):
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump([], f, indent=4)
        else:
            # Ensure file contains a valid list, overwrite if empty or corrupted
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                if not content:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump([], f, indent=4)
            except Exception:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump([], f, indent=4)

def load_json(file_path):
    """Load and parse JSON from a file, returning a list. Re-initializes on corruptions."""
    create_database()
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, JSONDecodeError, TypeError, ValueError):
        # Gracefully handle corrupted or missing file by resetting it to empty list
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump([], f, indent=4)
        except Exception:
            pass
        return []

def save_json(file_path, data):
    """Save data list back to a JSON file."""
    create_database()
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, default=str)
        return True
    except Exception:
        return False

def find_user(username):
    """Search for a user by username."""
    users = load_json(USERS_FILE)
    for user in users:
        if user.get("username") == username:
            return user
    return None

def find_user_by_email(email):
    """Search for a user by email."""
    users = load_json(USERS_FILE)
    for user in users:
        if user.get("email") == email:
            return user
    return None

def save_user(user_data):
    """Register a new user entry in users.json."""
    users = load_json(USERS_FILE)
    users.append(user_data)
    return save_json(USERS_FILE, users)

def save_task(task_data):
    """Save a new task entry in tasks.json."""
    tasks = load_json(TASKS_FILE)
    tasks.append(task_data)
    return save_json(TASKS_FILE, tasks)

def update_task(task_id, updated_fields):
    """Update field values of an existing task."""
    tasks = load_json(TASKS_FILE)
    for task in tasks:
        if task.get("task_id") == task_id:
            task.update(updated_fields)
            return save_json(TASKS_FILE, tasks)
    return False

def delete_task(task_id, permanent=False):
    """Soft delete (moves to history) or permanently deletes a task."""
    tasks = load_json(TASKS_FILE)
    if permanent:
        tasks = [t for t in tasks if t.get("task_id") != task_id]
        return save_json(TASKS_FILE, tasks)
    else:
        from utils.helpers import current_datetime
        for task in tasks:
            if task.get("task_id") == task_id:
                task["deleted_date"] = current_datetime()
                return save_json(TASKS_FILE, tasks)
    return False

def restore_task(task_id):
    """Restore a soft-deleted task back to the active tasks list."""
    tasks = load_json(TASKS_FILE)
    for task in tasks:
        if task.get("task_id") == task_id:
            task["deleted_date"] = None
            return save_json(TASKS_FILE, tasks)
    return False
