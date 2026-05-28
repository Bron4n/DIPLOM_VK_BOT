import argparse
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from database.db import get_connection


DEFAULT_POSITIONS = [
    ("Администратор", "fixed", 50000),
    ("Бариста", "hourly", 300),
    ("Продавец", "percent", 10),
]


def upsert_position(cursor, name: str, payment_type: str, rate: float) -> int:
    cursor.execute("SELECT id FROM positions WHERE name = ?", (name,))
    row = cursor.fetchone()

    if row:
        cursor.execute(
            "UPDATE positions SET payment_type = ?, rate = ? WHERE id = ?",
            (payment_type, rate, row["id"]),
        )
        return row["id"]

    cursor.execute(
        "INSERT INTO positions (name, payment_type, rate) VALUES (?, ?, ?)",
        (name, payment_type, rate),
    )
    return cursor.lastrowid


def upsert_admin(cursor, vk_id: int, name: str, position_id: int) -> None:
    cursor.execute(
        """
        INSERT INTO employees (vk_id, name, role, position_id, is_active)
        VALUES (?, ?, 'admin', ?, 1)
        ON CONFLICT(vk_id) DO UPDATE SET
            name = excluded.name,
            role = 'admin',
            position_id = excluded.position_id,
            is_active = 1
        """,
        (vk_id, name, position_id),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize VK Salary Bot database.")
    parser.add_argument("--admin-vk-id", type=int, help="VK ID первого администратора")
    parser.add_argument("--admin-name", default="Администратор", help="Имя первого администратора")
    args = parser.parse_args()

    conn = get_connection()
    cursor = conn.cursor()

    admin_position_id = None
    for name, payment_type, rate in DEFAULT_POSITIONS:
        position_id = upsert_position(cursor, name, payment_type, rate)
        if name == "Администратор":
            admin_position_id = position_id

    if args.admin_vk_id:
        upsert_admin(cursor, args.admin_vk_id, args.admin_name, admin_position_id)

    conn.commit()
    conn.close()

    print("База данных инициализирована.")
    if args.admin_vk_id:
        print(f"Администратор создан/обновлен: {args.admin_name} (VK ID: {args.admin_vk_id})")
    else:
        print("Должности созданы. Для первого входа добавьте администратора через --admin-vk-id.")


if __name__ == "__main__":
    main()
