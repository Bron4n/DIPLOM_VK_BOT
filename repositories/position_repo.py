from database.db import get_connection
from logger import log_error, log_info


def get_all_positions():
    """Получает все должности"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT id, name, payment_type, rate FROM positions")
        rows = cursor.fetchall()
        return rows

    except Exception as e:
        log_error("DB_ERROR", "Failed to get all positions", e)
        return []

    finally:
        conn.close()


def update_position_rate(position_id: int, new_rate: float):
    """Обновляет ставку для должности"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE positions
            SET rate = ?
            WHERE id = ?
        """, (new_rate, position_id))

        conn.commit()
        log_info(f"Position {position_id} rate updated to {new_rate}")
        return True

    except Exception as e:
        log_error("DB_ERROR", f"Failed to update position {position_id} rate", e)
        return False

    finally:
        conn.close()
