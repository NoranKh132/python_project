# Crowd Funding Console App (Python)

## main.py


import json
import re
import uuid
from datetime import datetime
from pathlib import Path


DATA_DIR = Path("data")
USERS_FILE = DATA_DIR / "users.json"
PROJECTS_FILE = DATA_DIR / "projects.json"

DATE_FORMAT = "%Y-%m-%d"


# ---------- File Helpers ----------

def setup_files():
    DATA_DIR.mkdir(exist_ok=True)

    if not USERS_FILE.exists():
        USERS_FILE.write_text("[]", encoding="utf-8")

    if not PROJECTS_FILE.exists():
        PROJECTS_FILE.write_text("[]", encoding="utf-8")


def load_json(file_path):
    try:
        return json.loads(file_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def save_json(file_path, data):
    file_path.write_text(json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8")


# ---------- Validation ----------

def is_valid_email(email):
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None


def is_valid_egyptian_phone(phone):
    pattern = r"^01[0125][0-9]{8}$"
    return re.match(pattern, phone) is not None


def is_strong_password(password):
    if len(password) < 8:
        return False

    has_letter = re.search(r"[A-Za-z]", password)
    has_digit = re.search(r"[0-9]", password)

    return bool(has_letter and has_digit)


def input_date(message):
    while True:
        date_str = input(message).strip()

        try:
            return datetime.strptime(date_str, DATE_FORMAT).date()
        except ValueError:
            print("❌ Invalid date format. Use YYYY-MM-DD")


def input_positive_number(message):
    while True:
        value = input(message).strip()

        try:
            number = float(value)

            if number <= 0:
                print("❌ Value must be greater than 0")
                continue

            return number

        except ValueError:
            print("❌ Enter a valid number")


# ---------- Authentication ----------

def register():
    users = load_json(USERS_FILE)

    print("\n===== Register =====")

    first_name = input("First name: ").strip()
    last_name = input("Last name: ").strip()

    while True:
        email = input("Email: ").strip().lower()

        if not is_valid_email(email):
            print("❌ Invalid email format")
            continue

        if any(user["email"] == email for user in users):
            print("❌ Email already exists")
            continue

        break

    while True:
        password = input("Password: ").strip()
        confirm_password = input("Confirm password: ").strip()

        if password != confirm_password:
            print("❌ Passwords do not match")
            continue

        if not is_strong_password(password):
            print("❌ Password must contain letters and numbers and be at least 8 chars")
            continue

        break

    while True:
        phone = input("Egyptian mobile number: ").strip()

        if not is_valid_egyptian_phone(phone):
            print("❌ Invalid Egyptian phone number")
            continue

        break

    user = {
        "id": str(uuid.uuid4()),
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "password": password,
        "phone": phone,
        "active": True
    }

    users.append(user)
    save_json(USERS_FILE, users)

    print("✅ Registration successful")



def login():
    users = load_json(USERS_FILE)

    print("\n===== Login =====")

    email = input("Email: ").strip().lower()
    password = input("Password: ").strip()

    for user in users:
        if user["email"] == email and user["password"] == password:
            print(f"✅ Welcome {user['first_name']}")
            return user

    print("❌ Invalid email or password")
    return None


# ---------- Projects ----------

def create_project(current_user):
    projects = load_json(PROJECTS_FILE)

    print("\n===== Create Project =====")

    title = input("Title: ").strip()
    details = input("Details: ").strip()
    total_target = input_positive_number("Total target in EGP: ")

    while True:
        start_date = input_date("Start date YYYY-MM-DD: ")
        end_date = input_date("End date YYYY-MM-DD: ")

        if start_date >= end_date:
            print("❌ Start date must be before end date")
            continue

        break

    project = {
        "id": str(uuid.uuid4()),
        "owner_id": current_user["id"],
        "owner_email": current_user["email"],
        "title": title,
        "details": details,
        "total_target": total_target,
        "currency": "EGP",
        "start_date": start_date.strftime(DATE_FORMAT),
        "end_date": end_date.strftime(DATE_FORMAT)
    }

    projects.append(project)
    save_json(PROJECTS_FILE, projects)

    print("✅ Project created successfully")



def view_all_projects():
    projects = load_json(PROJECTS_FILE)

    print("\n===== All Projects =====")

    if not projects:
        print("No projects found")
        return

    for index, project in enumerate(projects, start=1):
        print("\n" + "-" * 40)
        print(f"Project #{index}")
        print(f"Title: {project['title']}")
        print(f"Details: {project['details']}")
        print(f"Target: {project['total_target']} EGP")
        print(f"Start Date: {project['start_date']}")
        print(f"End Date: {project['end_date']}")



def edit_project(current_user):
    projects = load_json(PROJECTS_FILE)

    my_projects = [p for p in projects if p['owner_id'] == current_user['id']]

    if not my_projects:
        print("❌ You do not have projects")
        return

    for i, project in enumerate(my_projects, start=1):
        print(f"{i}. {project['title']}")

    choice = int(input("Choose project number: ")) - 1

    if choice < 0 or choice >= len(my_projects):
        print("❌ Invalid choice")
        return

    selected_project = my_projects[choice]

    new_title = input("New title: ").strip()
    new_details = input("New details: ").strip()

    for project in projects:
        if project['id'] == selected_project['id']:
            if new_title:
                project['title'] = new_title

            if new_details:
                project['details'] = new_details

    save_json(PROJECTS_FILE, projects)

    print("✅ Project updated")



def delete_project(current_user):
    projects = load_json(PROJECTS_FILE)

    my_projects = [p for p in projects if p['owner_id'] == current_user['id']]

    if not my_projects:
        print("❌ You do not have projects")
        return

    for i, project in enumerate(my_projects, start=1):
        print(f"{i}. {project['title']}")

    choice = int(input("Choose project number: ")) - 1

    if choice < 0 or choice >= len(my_projects):
        print("❌ Invalid choice")
        return

    selected_project = my_projects[choice]

    projects = [p for p in projects if p['id'] != selected_project['id']]

    save_json(PROJECTS_FILE, projects)

    print("✅ Project deleted")



def search_projects_by_date():
    projects = load_json(PROJECTS_FILE)

    search_date = input_date("Enter date YYYY-MM-DD: ")

    found = False

    for project in projects:
        start = datetime.strptime(project['start_date'], DATE_FORMAT).date()
        end = datetime.strptime(project['end_date'], DATE_FORMAT).date()

        if start <= search_date <= end:
            found = True
            print("\n" + "-" * 40)
            print(f"Title: {project['title']}")
            print(f"Details: {project['details']}")
            print(f"Target: {project['total_target']} EGP")

    if not found:
        print("No matching projects found")


# ---------- Menus ----------

def project_menu(current_user):
    while True:
        print("\n========== Projects Menu ==========")
        print("1. Create Project")
        print("2. View All Projects")
        print("3. Edit My Project")
        print("4. Delete My Project")
        print("5. Search Projects By Date")
        print("6. Logout")

        choice = input("Choose option: ").strip()

        if choice == "1":
            create_project(current_user)

        elif choice == "2":
            view_all_projects()

        elif choice == "3":
            edit_project(current_user)

        elif choice == "4":
            delete_project(current_user)

        elif choice == "5":
            search_projects_by_date()

        elif choice == "6":
            print("Logged out")
            break

        else:
            print("❌ Invalid choice")



def main_menu():
    while True:
        print("\n========== Crowd Funding App ==========")
        print("1. Register")
        print("2. Login")
        print("3. Exit")

        choice = input("Choose option: ").strip()

        if choice == "1":
            register()

        elif choice == "2":
            user = login()

            if user:
                project_menu(user)

        elif choice == "3":
            print("Goodbye")
            break

        else:
            print("❌ Invalid choice")


if __name__ == "__main__":
    setup_files()
    main_menu()
