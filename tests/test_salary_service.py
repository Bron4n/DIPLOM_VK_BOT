import unittest

from services.salary_service import calculate_dual_salary, calculate_salary_breakdown


class SalaryServiceTest(unittest.TestCase):
    def test_hourly_salary_is_split_by_half_month(self):
        employee = {"rate": 500}
        shifts = [
            {"shift_date": "2026-05-01", "hours": 8, "revenue": None},
            {"shift_date": "2026-05-16", "hours": 6, "revenue": None},
        ]

        salary = calculate_dual_salary(employee, shifts, "hourly")

        self.assertEqual(salary.first_half, 4000)
        self.assertEqual(salary.second_half, 3000)
        self.assertEqual(salary.total(), 7000)

    def test_percent_salary_uses_revenue(self):
        employee = {"rate": 10}
        shifts = [
            {"shift_date": "2026-05-10", "hours": None, "revenue": 12000},
            {"shift_date": "2026-05-20", "hours": None, "revenue": 8000},
        ]

        salary = calculate_dual_salary(employee, shifts, "percent")

        self.assertEqual(salary.first_half, 1200)
        self.assertEqual(salary.second_half, 800)

    def test_adjustments_are_applied_to_matching_half(self):
        employee = {"rate": 30000}
        shifts = []
        adjustments = [
            {"adjustment_date": "2026-05-05", "amount": 1000},
            {"adjustment_date": "2026-05-25", "amount": -500},
        ]

        salary = calculate_dual_salary(employee, shifts, "fixed", adjustments)

        self.assertEqual(salary.first_half, 16000)
        self.assertEqual(salary.second_half, 14500)

    def test_salary_breakdown_contains_shifts_bonus_penalty_and_total(self):
        employee = {"rate": 500}
        shifts = [
            {"shift_date": "2026-05-01", "hours": 8, "revenue": None},
            {"shift_date": "2026-05-20", "hours": 4, "revenue": None},
        ]
        adjustments = [
            {"adjustment_date": "2026-05-03", "amount": 1000},
            {"adjustment_date": "2026-05-04", "amount": -500},
            {"adjustment_date": "2026-05-21", "amount": 300},
        ]

        breakdown = calculate_salary_breakdown(
            employee,
            shifts,
            "hourly",
            "first_half",
            adjustments,
        )

        self.assertEqual(breakdown["shifts_total"], 4000)
        self.assertEqual(breakdown["bonus_total"], 1000)
        self.assertEqual(breakdown["penalty_total"], 500)
        self.assertEqual(breakdown["total"], 4500)


if __name__ == "__main__":
    unittest.main()
