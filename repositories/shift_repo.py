from database.db import get_connection
from logger import log_error, log_info
import sqlite3


def add_shift(employee_id, position_id, shift_date, hours=None, revenue=None):
    """Добавляет смену сотрудника"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO shifts (employee_id, position_id, shift_date, hours, revenue)
            VALUES (?, ?, ?, ?, ?)
        """, (employee_id, position_id, shift_date, hours, revenue))

        conn.commit()
        log_info(f"Shift added for employee {employee_id} on {shift_date}")
        return True

    except sqlite3.IntegrityError as e:
        log_error("INTEGRITY_ERROR", f"Shift already exists for {employee_id} on {shift_date}", e)
        return False

    except Exception as e:
        log_error("DB_ERROR", f"Failed to add shift for employee {employee_id}", e)
        return False

    finally:
        conn.close()


def delete_shift(employee_id, shift_date):
    """Удаляет смену сотрудника. Возвращает True если смена удалена, False если смены не было или ошибка"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM shifts
            WHERE employee_id = ? AND shift_date = ?
        """, (employee_id, shift_date))

        conn.commit()
        
        # Проверяем, была ли удалена смена
        if cursor.rowcount > 0:
            log_info(f"Shift deleted for employee {employee_id} on {shift_date}")
            return True
        else:
            log_info(f"No shift found for employee {employee_id} on {shift_date}")
            return False

    except Exception as e:
        log_error("DB_ERROR", f"Failed to delete shift for employee {employee_id}", e)
        return False

    finally:
        conn.close()


def get_shifts_by_employee_month(employee_id: int, month: str):
    """Получает смены сотрудника за месяц (YYYY-MM)"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, employee_id, position_id, shift_date, hours, revenue
            FROM shifts
            WHERE employee_id = ?
            AND strftime('%Y-%m', shift_date) = ?
        """, (employee_id, month))

        rows = cursor.fetchall()
        return rows

    except Exception as e:
        log_error("DB_ERROR", f"Failed to get shifts for employee {employee_id} month {month}", e)
        return []

    finally:
        conn.close()
    return rows

