import os
import sqlite3

DB_PATH = os.getenv("SALARY_BOT_DB_PATH", "database/salary_bot.db")

CREATE_POSITIONS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS positions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    payment_type TEXT NOT NULL CHECK (payment_type IN ('fixed', 'hourly', 'percent')),
    rate REAL NOT NULL CHECK (rate >= 0)
)
"""

CREATE_EMPLOYEES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vk_id INTEGER NOT NULL UNIQUE,
    name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin', 'employee', 'manager')),
    position_id INTEGER NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    FOREIGN KEY (position_id) REFERENCES positions(id)
)
"""

CREATE_SHIFTS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS shifts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    position_id INTEGER NOT NULL,
    shift_date TEXT NOT NULL,
    hours REAL CHECK (hours IS NULL OR hours >= 0),
    revenue REAL CHECK (revenue IS NULL OR revenue >= 0),
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    FOREIGN KEY (position_id) REFERENCES positions(id),
    UNIQUE(employee_id, shift_date)
)
"""

CREATE_ADJUSTMENTS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS adjustments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    adjustment_date TEXT NOT NULL,
    amount REAL NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('bonus', 'penalty')),
    reason TEXT,
    FOREIGN KEY (employee_id) REFERENCES employees (id)
)
"""

CREATE_ADMIN_STATES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS admin_states (
    vk_id INTEGER PRIMARY KEY,
    step TEXT NOT NULL,
    data TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""

CREATE_MANAGER_STATES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS manager_states (
    vk_id INTEGER PRIMARY KEY,
    step TEXT NOT NULL,
    action TEXT NOT NULL,
    data TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""

def get_connection():
    db_dir = os.path.dirname(DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    
    # Включаем внешние ключи
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute(CREATE_POSITIONS_TABLE_SQL)
    conn.execute(CREATE_EMPLOYEES_TABLE_SQL)
    conn.execute(CREATE_SHIFTS_TABLE_SQL)
    conn.execute(CREATE_ADJUSTMENTS_TABLE_SQL)
    conn.execute(CREATE_ADMIN_STATES_TABLE_SQL)
    conn.execute(CREATE_MANAGER_STATES_TABLE_SQL)
    
    return conn
