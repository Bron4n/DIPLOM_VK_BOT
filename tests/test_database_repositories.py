import os
import tempfile
import unittest

import database.db as db
from repositories.adjustment_repo import add_adjustment, get_adjustments_by_employee_month
from repositories.employee_repo import add_employee, deactivate_employee, get_employee_by_vk_id
from repositories.shift_repo import add_shift, get_shifts_by_employee_month
from repositories.state_repo import (
    get_admin_state,
    get_manager_state,
    save_admin_state,
    save_manager_state,
)


class RepositoryTest(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory(dir="/private/tmp")
        db.DB_PATH = os.path.join(self.tmpdir.name, "salary_bot.db")

        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO positions (name, payment_type, rate) VALUES (?, ?, ?)",
            ("Бариста", "hourly", 500),
        )
        self.position_id = cursor.lastrowid
        cursor.execute(
            """
            INSERT INTO employees (vk_id, name, role, position_id)
            VALUES (?, ?, ?, ?)
            """,
            (12345, "Иван Иванов", "employee", self.position_id),
        )
        self.employee_id = cursor.lastrowid
        conn.commit()
        conn.close()

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_database_is_initialized_from_empty_file(self):
        employee = get_employee_by_vk_id(12345)

        self.assertIsNotNone(employee)
        self.assertEqual(employee["name"], "Иван Иванов")
        self.assertEqual(employee["payment_type"], "hourly")

    def test_shift_and_adjustment_repositories_round_trip(self):
        self.assertTrue(
            add_shift(
                employee_id=self.employee_id,
                position_id=self.position_id,
                shift_date="2026-05-06",
                hours=8,
            )
        )
        self.assertTrue(
            add_adjustment(
                employee_id=self.employee_id,
                amount=700,
                adjustment_type="bonus",
                reason="Премия",
                adjustment_date="2026-05-07",
            )
        )

        shifts = get_shifts_by_employee_month(self.employee_id, "2026-05")
        adjustments = get_adjustments_by_employee_month(self.employee_id, "2026-05")

        self.assertEqual(len(shifts), 1)
        self.assertEqual(shifts[0]["hours"], 8)
        self.assertEqual(len(adjustments), 1)
        self.assertEqual(adjustments[0]["amount"], 700)

    def test_employee_can_be_added_and_deactivated(self):
        self.assertTrue(
            add_employee(
                vk_id=98765,
                name="Петр Петров",
                role="employee",
                position_id=self.position_id,
            )
        )

        employee = get_employee_by_vk_id(98765)
        self.assertIsNotNone(employee)
        self.assertEqual(employee["name"], "Петр Петров")
        self.assertEqual(employee["is_active"], 1)

        self.assertTrue(deactivate_employee(employee["id"]))
        inactive_employee = get_employee_by_vk_id(98765)
        self.assertEqual(inactive_employee["is_active"], 0)

    def test_expired_states_are_ignored_and_deleted(self):
        self.assertTrue(save_admin_state(12345, "delete_choose_position", {}))
        self.assertTrue(save_manager_state(12345, "choose_position", "change_role", {}))

        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE admin_states SET updated_at = datetime('now', '-13 hours') WHERE vk_id = ?",
            (12345,),
        )
        cursor.execute(
            "UPDATE manager_states SET updated_at = datetime('now', '-13 hours') WHERE vk_id = ?",
            (12345,),
        )
        conn.commit()
        conn.close()

        self.assertIsNone(get_admin_state(12345))
        self.assertIsNone(get_manager_state(12345))

        conn = db.get_connection()
        cursor = conn.cursor()
        admin_count = cursor.execute(
            "SELECT COUNT(*) FROM admin_states WHERE vk_id = ?",
            (12345,),
        ).fetchone()[0]
        manager_count = cursor.execute(
            "SELECT COUNT(*) FROM manager_states WHERE vk_id = ?",
            (12345,),
        ).fetchone()[0]
        conn.close()

        self.assertEqual(admin_count, 0)
        self.assertEqual(manager_count, 0)


if __name__ == "__main__":
    unittest.main()
