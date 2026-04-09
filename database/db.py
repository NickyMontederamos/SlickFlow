import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'slickflow.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()

    conn.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'employee',
        email TEXT
    )''')

    conn.execute('''CREATE TABLE IF NOT EXISTS workflows (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        priority TEXT DEFAULT 'Medium',
        status TEXT DEFAULT 'Active',
        created_by INTEGER,
        created_at TEXT,
        FOREIGN KEY (created_by) REFERENCES users(id)
    )''')

    conn.execute('''CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        assigned_to INTEGER,
        due_date TEXT,
        priority TEXT DEFAULT 'Medium',
        status TEXT DEFAULT 'Open',
        workflow_id INTEGER,
        notes TEXT,
        created_at TEXT,
        FOREIGN KEY (assigned_to) REFERENCES users(id),
        FOREIGN KEY (workflow_id) REFERENCES workflows(id)
    )''')

    # Seed default admin
    existing = conn.execute("SELECT * FROM users WHERE username='admin'").fetchone()
    if not existing:
        conn.execute("INSERT INTO users (full_name, username, password, role, email) VALUES (?,?,?,?,?)",
            ('Nicole Montederamos', 'admin', 'admin123', 'admin', 'nd.montederamos@gmail.com'))
        conn.execute("INSERT INTO users (full_name, username, password, role, email) VALUES (?,?,?,?,?)",
            ('John Manager', 'manager1', 'pass123', 'manager', 'manager@slicklab.digital'))
        conn.execute("INSERT INTO users (full_name, username, password, role, email) VALUES (?,?,?,?,?)",
            ('Jane Employee', 'employee1', 'pass123', 'employee', 'employee@slicklab.digital'))

        # Seed sample workflows
        conn.execute("INSERT INTO workflows (title, description, priority, status, created_by, created_at) VALUES (?,?,?,?,?,?)",
            ('Onboarding Process', 'New employee onboarding workflow', 'High', 'Active', 1, '2026-04-01 09:00:00'))
        conn.execute("INSERT INTO workflows (title, description, priority, status, created_by, created_at) VALUES (?,?,?,?,?,?)",
            ('IT Infrastructure Upgrade', 'Upgrade servers and network equipment', 'Critical', 'Active', 1, '2026-04-05 10:00:00'))

        # Seed sample tasks
        conn.execute("INSERT INTO tasks (title, assigned_to, due_date, priority, status, workflow_id, notes, created_at) VALUES (?,?,?,?,?,?,?,?)",
            ('Setup workstation', 2, '2026-04-15', 'High', 'In Progress', 1, 'Install OS and software', '2026-04-01 09:00:00'))
        conn.execute("INSERT INTO tasks (title, assigned_to, due_date, priority, status, workflow_id, notes, created_at) VALUES (?,?,?,?,?,?,?,?)",
            ('Create email account', 3, '2026-04-12', 'Medium', 'Done', 1, 'Use company email format', '2026-04-01 09:30:00'))
        conn.execute("INSERT INTO tasks (title, assigned_to, due_date, priority, status, workflow_id, notes, created_at) VALUES (?,?,?,?,?,?,?,?)",
            ('Backup server data', 2, '2026-04-10', 'Critical', 'Open', 2, 'Full backup before upgrade', '2026-04-05 10:00:00'))
        conn.execute("INSERT INTO tasks (title, assigned_to, due_date, priority, status, workflow_id, notes, created_at) VALUES (?,?,?,?,?,?,?,?)",
            ('Install network switches', 3, '2026-04-20', 'High', 'Open', 2, 'Replace 3 old switches', '2026-04-05 11:00:00'))

        conn.commit()
        print("Database initialized with seed data.")
    conn.close()
