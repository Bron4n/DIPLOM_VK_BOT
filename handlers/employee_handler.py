"""Employee handler - обработчик команд сотрудника и общих действий."""

import datetime

from vkbottle.bot import Message
from vkbottle import Keyboard, Text

from repositories.shift_repo import get_shifts_by_employee_month
from repositories.adjustment_repo import get_adjustments_by_employee_month
from services.salary_service import calculate_dual_salary
from utils.date_utils import get_current_month
from utils.format_utils import format_money, format_number
from utils.message_utils import answer_message

from constants import *


async def handle_employee_message(message: Message, user: dict, text: str, payload: dict, get_keyboard_fn):
    """
    Основной обработчик сообщений для сотрудника.
    
    Args:
        message: Сообщение от пользователя
        user: Данные пользователя
        text: Текст сообщения в нижнем регистре
        payload: Распарсенный payload
        get_keyboard_fn: Функция для получения клавиатуры по роли
    """

    # =========================================================
    # PROFILE
    # =========================================================
    if text == BUTTON_PROFILE.lower():
        await _show_profile(message, user, get_keyboard_fn)
        return

    # =========================================================
    # MY SALARY
    # =========================================================
    if text == BUTTON_MY_SALARY.lower():
        await _show_salary(message, user, get_keyboard_fn)
        return

    # =========================================================
    # MY SHIFTS
    # =========================================================
    if text == BUTTON_MY_SHIFTS.lower():
        await _show_shifts_month_choice(message, user)
        return

    # =====================================================
    # SELECT MONTH FOR SHIFTS
    # =====================================================
    if payload and payload.get("type") == PAYLOAD_TYPE_SELECT_MONTH:
        await _show_shifts_for_month(message, user, payload["month"], get_keyboard_fn)
        return

    await answer_message(message, "Команда не распознана.", keyboard=get_keyboard_fn(user))


async def _show_profile(message: Message, user: dict, get_keyboard_fn):
    """Показать профиль пользователя."""
    try:
        rate_value = user['rate']
    except (KeyError, TypeError):
        rate_value = None

    if rate_value is None:
        rate_str = "Ставка не указана"
    else:
        if user["payment_type"] == PAYMENT_HOURLY:
            rate_str = f"{format_money(rate_value)}/час"
        elif user["payment_type"] == PAYMENT_PERCENT:
            rate_str = f"{format_number(rate_value)}%"
        else:
            rate_str = f"{format_money(rate_value)} фиксировано"

    role_label = {
        ROLE_ADMIN: "Админ",
        ROLE_MANAGER: "Управляющий",
        ROLE_EMPLOYEE: "Сотрудник"
    }.get(user["role"], user["role"])

    await answer_message(message, 
        f"{user['name']}\n"
        f"{user['position_name']}\n"
        f"{rate_str}\n"
        f"{role_label}",
        keyboard=get_keyboard_fn(user)
    )


async def _show_salary(message: Message, user: dict, get_keyboard_fn):
    """Показать зарплату сотрудника за текущий месяц."""
    month = get_current_month()
    shifts = get_shifts_by_employee_month(user["id"], month)
    adjustments = get_adjustments_by_employee_month(user["id"], month)
    salary = calculate_dual_salary(user, shifts, user["payment_type"], adjustments)

    await answer_message(message, 
        f"Зарплата за {month}\n\n"
        f"20 число\n{format_money(salary.first_half)}\n\n"
        f"5 число\n{format_money(salary.second_half)}",
        keyboard=get_keyboard_fn(user)
    )


async def _show_shifts_month_choice(message: Message, user: dict):
    """Показать выбор месяца для просмотра смен."""
    current_month = datetime.datetime.now().strftime("%Y-%m")
    prev_month = (datetime.datetime.now().replace(day=1) - datetime.timedelta(days=1)).strftime("%Y-%m")

    kb = Keyboard(inline=True)
    kb.add(Text(f"Текущий ({current_month})", payload={
        "type": PAYLOAD_TYPE_SELECT_MONTH,
        "month": current_month
    }))
    kb.add(Text(f"Прошлый ({prev_month})", payload={
        "type": PAYLOAD_TYPE_SELECT_MONTH,
        "month": prev_month
    }))

    await answer_message(message, "Выберите месяц:", keyboard=kb.get_json())


async def _show_shifts_for_month(message: Message, user: dict, month: str, get_keyboard_fn):
    """Показать смены за выбранный месяц."""
    shifts = get_shifts_by_employee_month(user["id"], month)
    adjustments = get_adjustments_by_employee_month(user["id"], month)

    if not shifts and not adjustments:
        await answer_message(message, 
            f"За {month} смен пока нет.\nБонусов и штрафов тоже нет.",
            keyboard=get_keyboard_fn(user)
        )
        return

    # Рассчитать сумму за каждую смену
    response = f"Смены за {month}\n\n"

    if shifts:
        for shift in shifts:
            value = shift["hours"] or shift["revenue"] or 0
            response += f"{shift['shift_date']}\n{format_number(value)}\n\n"

        total = sum((shift["hours"] or shift["revenue"] or 0) for shift in shifts)
        if user["payment_type"] == PAYMENT_HOURLY:
            label = "Общее количество часов"
        elif user["payment_type"] == PAYMENT_PERCENT:
            label = "Общая выручка"
        else:
            label = "Итого по сменам"
        response += f"{label}\n{format_number(total)}\n"
    else:
        response += "Смен нет.\n"

    if adjustments:
        bonus_total = 0
        penalty_total = 0
        response += "\nБонусы и штрафы\n\n"

        for adjustment in adjustments:
            amount = adjustment["amount"] or 0
            reason = adjustment["reason"] or "без причины"

            if amount >= 0:
                bonus_total += amount
                response += f"{adjustment['adjustment_date']}\nБонус {format_money(amount)}\n{reason}\n\n"
            else:
                penalty_total += abs(amount)
                response += f"{adjustment['adjustment_date']}\nШтраф {format_money(abs(amount))}\n{reason}\n\n"

        response += f"Итого бонусы\n{format_money(bonus_total)}\n\n"
        response += f"Итого штрафы\n{format_money(penalty_total)}"
    else:
        response += "\nБонусов и штрафов нет."

    await answer_message(message, response, keyboard=get_keyboard_fn(user))
