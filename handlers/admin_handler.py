"""Admin handler - обработчик команд администратора."""

import datetime
import json

from vkbottle.bot import Message
from vkbottle import Keyboard, Text

from repositories.shift_repo import (
    get_shifts_by_employee_month,
    delete_shift
)

from repositories.employee_repo import get_employees_by_position
from repositories.position_repo import get_all_positions

from repositories.state_repo import save_admin_state
from keyboards.common import get_cancel_keyboard, get_confirm_keyboard
from keyboards.pagination import get_paginated_inline_keyboard
from services.admin_shift_flow import (
    start_add_shift,
    start_delete_shift,
    get_state as get_admin_state,
    clear_state as clear_admin_state,
    save_shift
)
from utils.message_utils import answer_message

from constants import *


async def handle_admin_message(message: Message, user: dict, text: str, payload: dict, get_keyboard_fn):
    """
    Основной обработчик сообщений для администратора.
    
    Args:
        message: Сообщение от пользователя
        user: Данные пользователя
        text: Текст сообщения в нижнем регистре
        payload: Распарсенный payload
        get_keyboard_fn: Функция для получения клавиатуры по роли
    """
    admin_state = get_admin_state(user["vk_id"])

    if text == RESPONSE_CANCEL:
        # Если мы на этапе выбора сотрудника, вернуться на выбор должности
        if admin_state and admin_state["step"] in ("choose_employee", "delete_choose_employee"):
            if admin_state["step"] == "choose_employee":
                admin_state["step"] = "choose_position"
            else:
                admin_state["step"] = "delete_choose_position"
            save_admin_state(user["vk_id"], admin_state["step"], admin_state["data"])
            
            positions = get_all_positions()
            list_name = "add_positions" if admin_state["step"] == "choose_position" else "delete_positions"
            payload_type = PAYLOAD_TYPE_POSITION if admin_state["step"] == "choose_position" else PAYLOAD_TYPE_DEL_POSITION
            keyboard = _build_position_keyboard(positions, list_name, payload_type)
            await answer_message(message, "Выберите должность:", keyboard=keyboard)
            return
        
        # Иначе полностью отменить сценарий
        clear_admin_state(user["vk_id"])
        await answer_message(message, "Действие отменено.", keyboard=get_keyboard_fn(user))
        return

    if text == BUTTON_ADD_SHIFT.lower():
        clear_admin_state(user["vk_id"])
        await _start_add_shift_flow(message, user)
        return

    if text == BUTTON_DELETE_SHIFT.lower():
        clear_admin_state(user["vk_id"])
        await _start_delete_shift_flow(message, user)
        return

    # =========================================================
    # ОБЩИЕ КНОПКИ (Профиль, Моя зарплата, Мои смены)
    # =========================================================
    # Импортируем здесь чтобы избежать циклической зависимости
    from .employee_handler import (
        _show_profile,
        _show_salary,
        _show_shifts_month_choice,
        _show_shifts_for_month
    )

    if text == BUTTON_PROFILE.lower():
        clear_admin_state(user["vk_id"])
        await _show_profile(message, user, get_keyboard_fn)
        return

    if text == BUTTON_MY_SALARY.lower():
        clear_admin_state(user["vk_id"])
        await _show_salary(message, user, get_keyboard_fn)
        return

    if text == BUTTON_MY_SHIFTS.lower():
        clear_admin_state(user["vk_id"])
        await _show_shifts_month_choice(message, user)
        return

    if payload and payload.get("type") == PAYLOAD_TYPE_SELECT_MONTH:
        clear_admin_state(user["vk_id"])
        await _show_shifts_for_month(message, user, payload["month"], get_keyboard_fn)
        return

    # =========================================================
    # ADMIN FSM FLOW
    # =========================================================
    if admin_state:
        await _handle_admin_state(message, user, text, payload, admin_state, get_keyboard_fn)
        return

    await answer_message(message, "Команда не распознана.", keyboard=get_keyboard_fn(user))


async def _handle_admin_state(message: Message, user: dict, text: str, payload: dict, admin_state: dict, get_keyboard_fn):
    """Обработка FSM состояний администратора."""

    step = admin_state["step"]

    # =====================================================
    # ADD SHIFT FLOW
    # =====================================================

    if payload and payload.get("type") == PAYLOAD_TYPE_ADMIN_PAGE:
        await _show_admin_page(message, admin_state, payload)
        return

    if step == "choose_position" and payload:
        if payload.get("type") == PAYLOAD_TYPE_POSITION:
            employees = get_employees_by_position(payload["id"])
            
            # Проверяем, есть ли сотрудники на этой должности
            if not employees:
                await answer_message(message, 
                    "❌ На этой должности нет активных сотрудников",
                    keyboard=get_cancel_keyboard()
                )
                return
            
            admin_state["data"]["position_id"] = payload["id"]
            admin_state["data"]["payment_type"] = payload["payment_type"]
            admin_state["step"] = "choose_employee"
            save_admin_state(user["vk_id"], admin_state["step"], admin_state["data"])

            keyboard = _build_employee_keyboard(employees, "add_employees", PAYLOAD_TYPE_EMPLOYEE)
            await answer_message(message, "Выберите сотрудника:", keyboard=keyboard)
            return

    if step == "choose_employee" and payload:
        if payload.get("type") == PAYLOAD_TYPE_EMPLOYEE:
            admin_state["data"]["employee_id"] = payload["id"]
            admin_state["step"] = "input_value"
            save_admin_state(user["vk_id"], admin_state["step"], admin_state["data"])

            if admin_state["data"]["payment_type"] == PAYMENT_HOURLY:
                await answer_message(message, "Введите часы (1–24):", keyboard=get_cancel_keyboard())
            else:
                await answer_message(message, "Введите выручку (от 500):", keyboard=get_cancel_keyboard())
            return

    if step == "input_value":
        try:
            value = float(text)
        except ValueError:
            await answer_message(message, "Введите число")
            return

        pt = admin_state["data"]["payment_type"]

        if pt == PAYMENT_HOURLY and not (0 < value <= 24):
            await answer_message(message, "Часы: 1–24")
            return

        if pt == PAYMENT_PERCENT and value < 500:
            await answer_message(message, "Минимум 500")
            return

        admin_state["data"]["value"] = value
        admin_state["step"] = "input_date"
        save_admin_state(user["vk_id"], admin_state["step"], admin_state["data"])

        kb = Keyboard(inline=True)
        kb.add(Text("Сегодня", payload={"type": "date", "value": "today"}))
        kb.add(Text("Вчера", payload={"type": "date", "value": "yesterday"}))
        kb.row()
        kb.add(Text("Позавчера", payload={"type": "date", "value": "day_before"}))
        kb.add(Text("Своя дата", payload={"type": "date", "value": "custom"}))

        await answer_message(message, "Выберите дату:", keyboard=kb.get_json())
        return

    # =====================================================
    # DATE PAYLOAD HANDLER
    # =====================================================
    if payload and payload.get("type") == PAYLOAD_TYPE_DATE:
        today = datetime.datetime.now().date()

        if payload["value"] == DATE_TODAY:
            admin_state["data"]["date"] = str(today)

        elif payload["value"] == DATE_YESTERDAY:
            admin_state["data"]["date"] = str(today - datetime.timedelta(days=1))

        elif payload["value"] == DATE_DAY_BEFORE:
            admin_state["data"]["date"] = str(today - datetime.timedelta(days=2))

        elif payload["value"] == DATE_CUSTOM:
            admin_state["step"] = "input_custom_date"
            save_admin_state(user["vk_id"], admin_state["step"], admin_state["data"])
            await answer_message(message, "Введите дату YYYY-MM-DD:", keyboard=get_cancel_keyboard())
            return

        admin_state["step"] = "confirm"
        save_admin_state(user["vk_id"], admin_state["step"], admin_state["data"])

        await answer_message(message, 
            f"Подтвердить смену на {admin_state['data']['date']}?",
            keyboard=get_confirm_keyboard()
        )
        return

    # =====================================================
    # CUSTOM DATE INPUT
    # =====================================================
    if step == "input_custom_date":
        try:
            datetime.datetime.strptime(text, "%Y-%m-%d")
        except ValueError:
            await answer_message(message, "Неверный формат YYYY-MM-DD")
            return

        admin_state["data"]["date"] = text
        admin_state["step"] = "confirm"
        save_admin_state(user["vk_id"], admin_state["step"], admin_state["data"])

        await answer_message(message, 
            f"Подтвердить смену на {text}?",
            keyboard=get_confirm_keyboard()
        )
        return

    # =====================================================
    # CONFIRM ADD SHIFT
    # =====================================================
    if step == "confirm":
        if text == RESPONSE_YES:
            success = save_shift(admin_state["data"])

            if success:
                await answer_message(message, "Смена добавлена ✔")
            else:
                await answer_message(message, "❌ Уже есть смена на эту дату")

            clear_admin_state(user["vk_id"])
            return

        if text == RESPONSE_NO:
            clear_admin_state(user["vk_id"])
            await answer_message(message, "Отменено", keyboard=get_keyboard_fn(user))
            return

    # =====================================================
    # DELETE FLOW
    # =====================================================

    if step == "delete_choose_position" and payload:
        if payload.get("type") == PAYLOAD_TYPE_DEL_POSITION:
            employees = get_employees_by_position(payload["id"])
            
            # Проверяем, есть ли сотрудники на этой должности
            if not employees:
                await answer_message(message, 
                    "❌ На этой должности нет активных сотрудников",
                    keyboard=get_cancel_keyboard()
                )
                return
            
            admin_state["data"]["position_id"] = payload["id"]
            admin_state["step"] = "delete_choose_employee"
            save_admin_state(user["vk_id"], admin_state["step"], admin_state["data"])

            keyboard = _build_employee_keyboard(employees, "delete_employees", PAYLOAD_TYPE_DEL_EMPLOYEE)
            await answer_message(message, "Выберите сотрудника:", keyboard=keyboard)
            return

    if step == "delete_choose_employee" and payload:
        if payload.get("type") == PAYLOAD_TYPE_DEL_EMPLOYEE:
            admin_state["data"]["employee_id"] = payload["id"]
            admin_state["step"] = "delete_input_date"
            save_admin_state(user["vk_id"], admin_state["step"], admin_state["data"])

            await answer_message(message, "Введите дату YYYY-MM-DD:", keyboard=get_cancel_keyboard())
            return

    if step == "delete_input_date":
        try:
            datetime.datetime.strptime(text, "%Y-%m-%d")
        except ValueError:
            await answer_message(message, "Неверная дата")
            return

        admin_state["data"]["date"] = text
        admin_state["step"] = "delete_confirm"
        save_admin_state(user["vk_id"], admin_state["step"], admin_state["data"])

        await answer_message(message, "Удалить смену?", keyboard=get_confirm_keyboard())
        return

    if step == "delete_confirm":
        if text == RESPONSE_YES:
            success = delete_shift(
                employee_id=admin_state["data"]["employee_id"],
                shift_date=admin_state["data"]["date"]
            )

            clear_admin_state(user["vk_id"])
            if success:
                await answer_message(message, "Смена удалена ✔")
            else:
                await answer_message(message, "❌ Смены не найдено на эту дату")
            return

        if text == RESPONSE_NO:
            clear_admin_state(user["vk_id"])
            await answer_message(message, "Отменено", keyboard=get_keyboard_fn(user))
            return

    await answer_message(message, 
        "Продолжите действие или нажмите «Отмена».",
        keyboard=get_cancel_keyboard()
    )


async def _start_add_shift_flow(message: Message, user: dict):
    """Инициировать добавление смены."""
    start_add_shift(user["vk_id"])

    positions = get_all_positions()
    keyboard = _build_position_keyboard(positions, "add_positions", PAYLOAD_TYPE_POSITION)

    await answer_message(message, "Выберите должность:", keyboard=keyboard)


async def _start_delete_shift_flow(message: Message, user: dict):
    """Инициировать удаление смены."""
    start_delete_shift(user["vk_id"])

    positions = get_all_positions()
    keyboard = _build_position_keyboard(positions, "delete_positions", PAYLOAD_TYPE_DEL_POSITION)

    await answer_message(message, "Выберите должность:", keyboard=keyboard)


async def _show_admin_page(message: Message, admin_state: dict, payload: dict):
    """Показать следующую страницу списка в админском сценарии."""
    list_name = payload.get("list")
    page = int(payload.get("page", 0))

    if list_name == "add_positions":
        keyboard = _build_position_keyboard(get_all_positions(), list_name, PAYLOAD_TYPE_POSITION, page)
        await answer_message(message, "Выберите должность:", keyboard=keyboard)
        return

    if list_name == "delete_positions":
        keyboard = _build_position_keyboard(get_all_positions(), list_name, PAYLOAD_TYPE_DEL_POSITION, page)
        await answer_message(message, "Выберите должность:", keyboard=keyboard)
        return

    position_id = admin_state["data"].get("position_id")
    if not position_id:
        await answer_message(message, "Сначала выберите должность.")
        return

    employees = get_employees_by_position(position_id)
    if list_name == "add_employees":
        keyboard = _build_employee_keyboard(employees, list_name, PAYLOAD_TYPE_EMPLOYEE, page)
        await answer_message(message, "Выберите сотрудника:", keyboard=keyboard)
        return

    if list_name == "delete_employees":
        keyboard = _build_employee_keyboard(employees, list_name, PAYLOAD_TYPE_DEL_EMPLOYEE, page)
        await answer_message(message, "Выберите сотрудника:", keyboard=keyboard)
        return


def _build_position_keyboard(positions, list_name: str, item_payload_type: str, page: int = 0):
    items = [dict(position) for position in positions if position["payment_type"] != PAYMENT_FIXED]

    keyboard, _, _ = get_paginated_inline_keyboard(
        items,
        page,
        lambda position: {
            "type": item_payload_type,
            "id": position["id"],
            "payment_type": position["payment_type"],
        },
        lambda next_page: {
            "type": PAYLOAD_TYPE_ADMIN_PAGE,
            "list": list_name,
            "page": next_page,
        },
    )
    return keyboard


def _build_employee_keyboard(employees, list_name: str, item_payload_type: str, page: int = 0):
    items = [dict(employee) for employee in employees]

    keyboard, _, _ = get_paginated_inline_keyboard(
        items,
        page,
        lambda employee: {
            "type": item_payload_type,
            "id": employee["id"],
        },
        lambda next_page: {
            "type": PAYLOAD_TYPE_ADMIN_PAGE,
            "list": list_name,
            "page": next_page,
        },
    )
    return keyboard
