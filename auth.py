import csv
import os

USER_FILE = 'users.csv'
FIELDNAMES = ['username', 'password', 'role']

def user_exists(username):
    """Check if a username already exists in the CSV."""
    if not os.path.exists(USER_FILE):
        return False

    with open(USER_FILE, newline='') as f:
        reader = csv.DictReader(f)
        return any(row['username'] == username for row in reader)


def login_user(username, password):
    """Authenticate user and return role if credentials match."""
    if not os.path.exists(USER_FILE):
        return None

    with open(USER_FILE, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['username'] == username and row['password'] == password:
                return row['role']
    return None


def signup_user(username, password, role):
    """Register a new user if username is unique."""
    if user_exists(username):
        return False

    file_exists = os.path.exists(USER_FILE)
    with open(USER_FILE, 'a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if not file_exists or f.tell() == 0:
            writer.writeheader()
        writer.writerow({'username': username, 'password': password, 'role': role})
    return True