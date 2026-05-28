import os
import random
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from database.db import get_connection


START_DATE = "2026-05-01"
END_DATE = "2026-05-15"
SHIFTS_PER_EMPLOYEE = 10


def get_active_employees(cursor):
    cursor.execute(
        """
        SELECT
            e.id,
            e.name,
            e.position_id,
            p.payment_type
        FROM employees e
        JOIN positions p ON p.id = e.position_id
        WHERE e.is_active = 1
        ORDER BY e.id
        """
    )
    return cursor.fetchall()


def demo_dates_for_employee(employee_id):
    rng = random.Random(202605 + employee_id)
    days = sorted(rng.sample(range(1, 16), SHIFTS_PER_EMPLOYEE))
    return [f"2026-05-{day:02d}" for day in days]


def demo_value_for_shift(employee_id, shift_index, payment_type):
    rng = random.Random(20260515 + employee_id * 100 + shift_index)

    if payment_type == "percent":
        return None, rng.randrange(45000, 165001, 500)

    if payment_type == "hourly":
        return rng.choice([6, 7, 8, 9, 10, 11, 12]), None

    return rng.choice([8, 9, 10]), None


def replace_first_half_shifts(cursor, employee):
    cursor.execute(
        """
        DELETE FROM shifts
        WHERE employee_id = ?
        AND shift_date BETWEEN ? AND ?
        """,
        (employee["id"], START_DATE, END_DATE),
    )

    for index, shift_date in enumerate(demo_dates_for_employee(employee["id"]), start=1):
        hours, revenue = demo_value_for_shift(
            employee["id"],
            index,
            employee["payment_type"],
        )
        cursor.execute(
            """
            INSERT INTO shifts (employee_id, position_id, shift_date, hours, revenue)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                employee["id"],
                employee["position_id"],
                shift_date,
                hours,
                revenue,
            ),
        )


def main():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        employees = get_active_employees(cursor)

        for employee in employees:
            replace_first_half_shifts(cursor, employee)

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    print(
        f"Поставлено {len(employees) * SHIFTS_PER_EMPLOYEE} смен "
        f"для {len(employees)} сотрудников за {START_DATE} - {END_DATE}."
    )


if __name__ == "__main__":
    main()
