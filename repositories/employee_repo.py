from database.db import get_connection
from logger import log_error, log_info

def get_employees_by_position(position_id: int):
    """Получает сотрудников по должности"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                e.id,
                e.name,
                e.vk_id,
                e.role,
                p.id as position_id,
                p.name as position_name,
                p.payment_type,
                p.rate
            FROM employees e
            JOIN positions p ON e.position_id = p.id
            WHERE e.position_id = ?
            AND e.is_active = 1
        """, (position_id,))

        rows = cursor.fetchall()
        return rows
    except Exception as e:
        log_error("DB_ERROR", f"Failed to get employees by position {position_id}", e)
        return []
    finally:
        conn.close()


# -------------------------
# AUTH: один пользователь
# -------------------------
def get_employee_by_vk_id(vk_id: int):
    """Получает сотрудника по VK ID (для аутентификации)"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                e.id,
                e.name,
                e.vk_id,
                e.role,
                e.is_active,
                p.id as position_id,
                p.name as position_name,
                p.payment_type,
                p.rate
            FROM employees e
            JOIN positions p ON e.position_id = p.id
            WHERE e.vk_id = ?
        """, (vk_id,))

        employee = cursor.fetchone()
        return employee
    except Exception as e:
        log_error("DB_ERROR", f"Failed to get employee by VK ID {vk_id}", e)
        return None
    finally:
        conn.close()


def get_employee_by_id(employee_id: int):
    """Получает сотрудника по ID"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                e.id,
                e.name,
                e.vk_id,
                e.role,
                e.is_active,
                p.id as position_id,
                p.name as position_name,
                p.payment_type,
                p.rate
            FROM employees e
            JOIN positions p ON e.position_id = p.id
            WHERE e.id = ?
        """, (employee_id,))

        employee = cursor.fetchone()
        return employee
    except Exception as e:
        log_error("DB_ERROR", f"Failed to get employee by ID {employee_id}", e)
        return None
    finally:
        conn.close()


def update_employee_role(employee_id: int, new_role: str):
    """Изменяет роль сотрудника"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE employees
            SET role = ?
            WHERE id = ?
        """, (new_role, employee_id))

        conn.commit()
        log_info(f"Employee {employee_id} role updated to {new_role}")
        return True
    except Exception as e:
        log_error("DB_ERROR", f"Failed to update employee {employee_id} role", e)
        return False
    finally:
        conn.close()


def add_employee(vk_id: int, name: str, role: str, position_id: int):
    """Добавляет сотрудника или восстанавливает неактивного по VK ID."""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO employees (vk_id, name, role, position_id, is_active)
            VALUES (?, ?, ?, ?, 1)
            ON CONFLICT(vk_id) DO UPDATE SET
                name = excluded.name,
                role = excluded.role,
                position_id = excluded.position_id,
                is_active = 1
        """, (vk_id, name, role, position_id))

        conn.commit()
        log_info(f"Employee {name} ({vk_id}) added or restored")
        return True
    except Exception as e:
        log_error("DB_ERROR", f"Failed to add employee VK ID {vk_id}", e)
        return False
    finally:
        conn.close()


def deactivate_employee(employee_id: int):
    """Мягко удаляет сотрудника из активных списков."""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE employees
            SET is_active = 0
            WHERE id = ?
        """, (employee_id,))

        conn.commit()
        log_info(f"Employee {employee_id} deactivated")
        return cursor.rowcount > 0
    except Exception as e:
        log_error("DB_ERROR", f"Failed to deactivate employee {employee_id}", e)
        return False
    finally:
        conn.close()


# -------------------------
# ADMIN: список всех сотрудников
# -------------------------
def get_all_employees():
    """Получает всех активных сотрудников"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                e.id,
                e.name,
                e.vk_id,
                e.role,
                e.is_active,
                p.id as position_id,
                p.name as position_name,
                p.payment_type,
                p.rate
            FROM employees e
            JOIN positions p ON e.position_id = p.id
            WHERE e.is_active = 1
        """)

        rows = cursor.fetchall()
        return rows
    except Exception as e:
        log_error("DB_ERROR", "Failed to get all employees", e)
        return []
    finally:
        conn.close()
