from datetime import datetime
import sqlite3
from models import Salary


def _to_dict(obj):
    """Конвертировать sqlite3.Row или объект в dict."""
    if isinstance(obj, sqlite3.Row):
        return dict(obj)
    if isinstance(obj, dict):
        return obj
    # Для dataclass объектов
    if hasattr(obj, '__dict__'):
        return obj.__dict__
    return obj


def split_shifts(shifts):
    """Разделяет смены на две половины месяца (1-15 и 16-31)"""
    first_half = []
    second_half = []

    for shift in shifts:
        shift_dict = _to_dict(shift)
        day = int(shift_dict["shift_date"].split("-")[2])

        if 1 <= day <= 15:
            first_half.append(shift_dict)
        else:
            second_half.append(shift_dict)

    return first_half, second_half


def calculate_fixed(rate: float):
    """Расчёт фиксированной зарплаты (распределяется пополам)"""
    return rate / 2


def calculate_hourly(shifts, rate: float):
    """Расчёт почасовой зарплаты"""
    total = 0
    for s in shifts:
        s_dict = _to_dict(s)
        hours = s_dict.get("hours", 0)
        total += (hours or 0) * rate
    return total


def calculate_percent(shifts, rate: float):
    """Расчёт зарплаты по процентам от выручки"""
    total = 0
    for s in shifts:
        s_dict = _to_dict(s)
        revenue = s_dict.get("revenue", 0)
        total += (revenue or 0) * rate / 100
    return total


def calculate_dual_salary(employee, shifts, payment_type, adjustments=None):
    """
    Рассчитывает зарплату сотрудника за две половины месяца
    
    Args:
        employee: Employee объект или dict
        shifts: список Shift объектов или dict'ов
        payment_type: тип оплаты (hourly, percent, fixed)
        adjustments: список Adjustment объектов или dict'ов (опционально)
    
    Returns:
        Salary объект с полями first_half, second_half
    """
    first_half, second_half = split_shifts(shifts)
    
    # Получаем ставку (работает и с dict и с объектом)
    employee_dict = _to_dict(employee)
    rate = employee_dict.get("rate", 0)

    if payment_type == "hourly":
        salary = Salary(
            first_half=calculate_hourly(first_half, rate),
            second_half=calculate_hourly(second_half, rate)
        )
    elif payment_type == "percent":
        salary = Salary(
            first_half=calculate_percent(first_half, rate),
            second_half=calculate_percent(second_half, rate)
        )
    elif payment_type == "fixed":
        salary = Salary(
            first_half=calculate_fixed(rate),
            second_half=calculate_fixed(rate)
        )
    else:
        salary = Salary(first_half=0, second_half=0)

    # Применяем корректировки (бонусы/штрафы)
    if adjustments:
        for adj in adjustments:
            adj_dict = _to_dict(adj)
            adjustment_date = adj_dict["adjustment_date"]
            amount = adj_dict["amount"]
            
            day = int(adjustment_date.split("-")[2])
            if 1 <= day <= 15:
                salary.first_half += amount
            else:
                salary.second_half += amount

    return salary


def calculate_salary_breakdown(employee, shifts, payment_type, period, adjustments=None):
    """
    Рассчитывает зарплату за выбранную половину месяца.

    period:
        first_half  -> выплата 20 числа
        second_half -> выплата 5 числа
    """
    first_half_shifts, second_half_shifts = split_shifts(shifts)
    target_shifts = first_half_shifts if period == "first_half" else second_half_shifts

    employee_dict = _to_dict(employee)
    rate = employee_dict.get("rate", 0)

    if payment_type == "hourly":
        shifts_total = calculate_hourly(target_shifts, rate)
    elif payment_type == "percent":
        shifts_total = calculate_percent(target_shifts, rate)
    elif payment_type == "fixed":
        shifts_total = calculate_fixed(rate)
    else:
        shifts_total = 0

    bonus_total = 0
    penalty_total = 0

    if adjustments:
        for adj in adjustments:
            adj_dict = _to_dict(adj)
            day = int(adj_dict["adjustment_date"].split("-")[2])
            is_first_half = 1 <= day <= 15

            if period == "first_half" and not is_first_half:
                continue
            if period == "second_half" and is_first_half:
                continue

            amount = adj_dict["amount"] or 0
            if amount >= 0:
                bonus_total += amount
            else:
                penalty_total += abs(amount)

    return {
        "shifts_total": shifts_total,
        "bonus_total": bonus_total,
        "penalty_total": penalty_total,
        "total": shifts_total + bonus_total - penalty_total,
    }


def get_period_label():
    """Возвращает метки для периодов выплаты"""
    return {
        "first_half": "выплата 20 числа",
        "second_half": "выплата 5 числа"
    }
