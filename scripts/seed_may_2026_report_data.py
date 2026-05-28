import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from database.db import get_connection
from repositories.adjustment_repo import get_adjustments_by_employee_month
from repositories.employee_repo import get_all_employees
from repositories.shift_repo import get_shifts_by_employee_month
from services.salary_service import calculate_salary_breakdown
from utils.format_utils import format_money


MONTH = "2026-05"
PERIOD = "first_half"
EXPECTED_TOTAL = "221 007 ₽"

POSITION_RATES = {
    "Управляющий": ("fixed", 200000),
    "Шеф-повар": ("fixed", 200000),
    "Кальянный мастер": ("percent", 6.5),
}

BARHUDAROV_SHIFTS = [
    ("2026-05-01", 87544),
    ("2026-05-03", 83540),
    ("2026-05-09", 86647),
    ("2026-05-15", 65456),
]

ZERO_FIRST_HALF_EMPLOYEES = [
    "Морозова Алина Павловна",
    "Волкова Мария Андреевна",
    "Никитин Максим Сергеевич",
    "Егоров Иван Дмитриевич",
    "Крылова Дарья Олеговна",
    "Федорова Софья Ильинична",
    "Павлова Вероника Алексеевна",
    "Романова Ксения Сергеевна",
    "Орлов Михаил Павлович",
    "Смирнов Денис Андреевич",
    "Васильев Кирилл Олегович",
    "Гришина Анна Сергеевна",
    "Зайцев Илья Максимович",
    "Петров Никита Александрович",
    "Семенов Роман Игоревич",
    "Иванова Полина Дмитриевна",
    "Михайлова Виктория Романовна",
    "Новикова Арина Сергеевна",
    "Алексеева Екатерина Олеговна",
    "Лебедева Милана Андреевна",
    "Козлова Валерия Павловна",
    "Сидорова Наталья Ивановна",
    "Громова Татьяна Петровна",
    "Беляева Ольга Николаевна",
    "Комарова Анастасия Евгеньевна",
    "Тихонова Юлия Александровна",
    "Макарова Ирина Сергеевна",
    "Захарова Светлана Андреевна",
    "Борисова Надежда Игоревна",
    "Фролов Алексей Михайлович",
    "Гордеев Павел Николаевич",
    "Андреев Сергей Викторович",
]


def update_position_rates(cursor):
    for name, (payment_type, rate) in POSITION_RATES.items():
        cursor.execute(
            "UPDATE positions SET payment_type = ?, rate = ? WHERE name = ?",
            (payment_type, rate, name),
        )
        if cursor.rowcount == 0:
            raise RuntimeError(f"Position not found: {name}")


def get_employee(cursor, name):
    cursor.execute(
        """
        SELECT e.id, e.position_id
        FROM employees e
        WHERE e.name = ? AND e.is_active = 1
        """,
        (name,),
    )
    employee = cursor.fetchone()
    if not employee:
        raise RuntimeError(f"Active employee not found: {name}")
    return employee


def clear_first_half_activity(cursor, employee_id):
    cursor.execute(
        """
        DELETE FROM shifts
        WHERE employee_id = ?
        AND shift_date BETWEEN '2026-05-01' AND '2026-05-15'
        """,
        (employee_id,),
    )
    cursor.execute(
        """
        DELETE FROM adjustments
        WHERE employee_id = ?
        AND adjustment_date BETWEEN '2026-05-01' AND '2026-05-15'
        """,
        (employee_id,),
    )


def seed_barhudarov_shifts(cursor):
    employee = get_employee(cursor, "Бархударов Дмитрий Андреевич")
    clear_first_half_activity(cursor, employee["id"])

    for shift_date, revenue in BARHUDAROV_SHIFTS:
        cursor.execute(
            """
            INSERT INTO shifts (employee_id, position_id, shift_date, hours, revenue)
            VALUES (?, ?, ?, NULL, ?)
            """,
            (employee["id"], employee["position_id"], shift_date, revenue),
        )


def clear_zero_employees(cursor):
    for name in ZERO_FIRST_HALF_EMPLOYEES:
        employee = get_employee(cursor, name)
        clear_first_half_activity(cursor, employee["id"])


def build_first_half_report():
    employees = get_all_employees()
    total = 0
    lines = [f"ЗП сотрудников за {MONTH}, выплата 20 число:", ""]

    for employee in employees:
        shifts = get_shifts_by_employee_month(employee["id"], MONTH)
        adjustments = get_adjustments_by_employee_month(employee["id"], MONTH)
        row = calculate_salary_breakdown(
            employee,
            shifts,
            employee["payment_type"],
            PERIOD,
            adjustments,
        )
        total += row["total"]
        lines.extend([employee["name"], format_money(row["total"]), ""])

    lines.extend(["Итого", format_money(total)])
    return "\n".join(lines), format_money(total)


def main():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        update_position_rates(cursor)
        clear_zero_employees(cursor)
        seed_barhudarov_shifts(cursor)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    report, total = build_first_half_report()
    print(report)
    if total != EXPECTED_TOTAL:
        raise RuntimeError(f"Expected total {EXPECTED_TOTAL}, got {total}")


if __name__ == "__main__":
    main()
