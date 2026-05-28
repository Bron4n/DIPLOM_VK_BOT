from database.db import get_connection
from logger import log_error, log_info


def add_adjustment(employee_id, amount, adjustment_type, reason, adjustment_date):
    """Добавляет бонус или штраф сотруднику"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO adjustments (employee_id, adjustment_date, amount, type, reason)
            VALUES (?, ?, ?, ?, ?)
        """, (employee_id, adjustment_date, amount, adjustment_type, reason))

        conn.commit()
        log_info(f"Adjustment ({adjustment_type}: {amount}) added for employee {employee_id}")
        return True

    except Exception as e:
        log_error("DB_ERROR", f"Failed to add adjustment for employee {employee_id}", e)
        return False

    finally:
        conn.close()


def get_adjustments_by_employee_month(employee_id: int, month: str):
    """Получает бонусы/штрафы сотрудника за месяц (YYYY-MM)"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, employee_id, adjustment_date, amount, type, reason
            FROM adjustments
            WHERE employee_id = ?
            AND strftime('%Y-%m', adjustment_date) = ?
        """, (employee_id, month))

        rows = cursor.fetchall()
        return rows

    except Exception as e:
        log_error("DB_ERROR", f"Failed to get adjustments for employee {employee_id} month {month}", e)
        return []

    finally:
        conn.close()
