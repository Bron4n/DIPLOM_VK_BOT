import json
import datetime
from database.db import get_connection
from logger import log_error, log_info

STATE_TTL_HOURS = 12


def _is_state_expired(updated_at: str) -> bool:
    try:
        updated = datetime.datetime.strptime(updated_at, "%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError):
        return True

    return datetime.datetime.utcnow() - updated > datetime.timedelta(hours=STATE_TTL_HOURS)


def save_admin_state(vk_id: int, step: str, data: dict) -> bool:
    """Сохраняет состояние админа в БД"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        data_json = json.dumps(data)
        
        cursor.execute("""
            INSERT OR REPLACE INTO admin_states (vk_id, step, data, updated_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        """, (vk_id, step, data_json))
        
        conn.commit()
        log_info(f"Admin state saved for VK ID {vk_id}, step {step}")
        return True
        
    except Exception as e:
        log_error("DB_ERROR", f"Failed to save admin state for {vk_id}", e)
        return False
    finally:
        conn.close()


def get_admin_state(vk_id: int) -> dict or None:
    """Загружает состояние админа из БД"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT step, data, updated_at FROM admin_states WHERE vk_id = ?
        """, (vk_id,))
        
        row = cursor.fetchone()
        
        if not row:
            return None

        if _is_state_expired(row["updated_at"]):
            cursor.execute("DELETE FROM admin_states WHERE vk_id = ?", (vk_id,))
            conn.commit()
            log_info(f"Admin state expired and cleared for VK ID {vk_id}")
            return None
        
        return {
            "step": row["step"],
            "data": json.loads(row["data"])
        }
        
    except Exception as e:
        log_error("DB_ERROR", f"Failed to get admin state for {vk_id}", e)
        return None
    finally:
        conn.close()


def clear_admin_state(vk_id: int) -> bool:
    """Удаляет состояние админа из БД"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM admin_states WHERE vk_id = ?", (vk_id,))
        
        conn.commit()
        log_info(f"Admin state cleared for VK ID {vk_id}")
        return True
        
    except Exception as e:
        log_error("DB_ERROR", f"Failed to clear admin state for {vk_id}", e)
        return False
    finally:
        conn.close()


def save_manager_state(vk_id: int, step: str, action: str, data: dict) -> bool:
    """Сохраняет состояние менеджера в БД"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        data_json = json.dumps(data)
        
        cursor.execute("""
            INSERT OR REPLACE INTO manager_states (vk_id, step, action, data, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (vk_id, step, action, data_json))
        
        conn.commit()
        log_info(f"Manager state saved for VK ID {vk_id}, action {action}")
        return True
        
    except Exception as e:
        log_error("DB_ERROR", f"Failed to save manager state for {vk_id}", e)
        return False
    finally:
        conn.close()


def get_manager_state(vk_id: int) -> dict or None:
    """Загружает состояние менеджера из БД"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT step, action, data, updated_at FROM manager_states WHERE vk_id = ?
        """, (vk_id,))
        
        row = cursor.fetchone()
        
        if not row:
            return None

        if _is_state_expired(row["updated_at"]):
            cursor.execute("DELETE FROM manager_states WHERE vk_id = ?", (vk_id,))
            conn.commit()
            log_info(f"Manager state expired and cleared for VK ID {vk_id}")
            return None
        
        return {
            "step": row["step"],
            "action": row["action"],
            "data": json.loads(row["data"])
        }
        
    except Exception as e:
        log_error("DB_ERROR", f"Failed to get manager state for {vk_id}", e)
        return None
    finally:
        conn.close()


def clear_manager_state(vk_id: int) -> bool:
    """Удаляет состояние менеджера из БД"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM manager_states WHERE vk_id = ?", (vk_id,))
        
        conn.commit()
        log_info(f"Manager state cleared for VK ID {vk_id}")
        return True
        
    except Exception as e:
        log_error("DB_ERROR", f"Failed to clear manager state for {vk_id}", e)
        return False
    finally:
        conn.close()
