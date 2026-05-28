"""Manager handler - обработчик команд управляющего."""

import datetime

from vkbottle.bot import Message
from vkbottle import Keyboard, Text

from repositories.employee_repo import (
    add_employee,
    deactivate_employee,
    get_employees_by_position,
    get_all_employees,
    get_employee_by_id,
    update_employee_role
)
from repositories.position_repo import get_all_positions, update_position_rate
from repositories.shift_repo import get_shifts_by_employee_month
from repositories.adjustment_repo import (
    add_adjustment,
    get_adjustments_by_employee_month
)

from repositories.state_repo import save_manager_state
from keyboards.common import get_cancel_keyboard, get_confirm_keyboard
from services.manager_flow import (
    start_manager_action,
    get_state as get_manager_state,
    clear_state as clear_manager_state,
    get_employees_keyboard as get_manager_employees_keyboard,
    get_roles_keyboard,
    get_adjustment_type_keyboard,
    get_positions_keyboard
)
from services.salary_service import calculate_salary_breakdown
from utils.format_utils import format_money
from utils.message_utils import answer_message

from constants import *


async def handle_manager_message(message: Message, user: dict, text: str, payload: dict, get_keyboard_fn):
    """
    Основной обработчик сообщений для управляющего.
    
    Args:
        message: Сообщение от пользователя
        user: Данные пользователя
        text: Текст сообщения в нижнем регистре
        payload: Распарсенный payload
        get_keyboard_fn: Функция для получения клавиатуры по роли
    """
    manager_state = get_manager_state(user["vk_id"])

    if text == RESPONSE_CANCEL:
        clear_manager_state(user["vk_id"])
        await answer_message(message, "Действие отменено.", keyboard=get_keyboard_fn(user))
        return

    if text == BUTTON_TEAM_SALARY.lower():
        clear_manager_state(user["vk_id"])
        await _start_team_salary_flow(message, user)
        return

    if text == BUTTON_CHANGE_RATE.lower():
        clear_manager_state(user["vk_id"])
        await _start_change_rate_flow(message, user)
        return

    if text == BUTTON_BONUS_PENALTY.lower():
        clear_manager_state(user["vk_id"])
        await _start_adjustment_flow(message, user)
        return

    if text == BUTTON_CHANGE_ROLE.lower():
        clear_manager_state(user["vk_id"])
        await _start_change_role_flow(message, user)
        return

    if text == BUTTON_ADD_EMPLOYEE.lower():
        clear_manager_state(user["vk_id"])
        await _start_add_employee_flow(message, user)
        return

    if text == BUTTON_DELETE_EMPLOYEE.lower():
        clear_manager_state(user["vk_id"])
        await _start_delete_employee_flow(message, user)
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
        clear_manager_state(user["vk_id"])
        await _show_profile(message, user, get_keyboard_fn)
        return

    if text == BUTTON_MY_SALARY.lower():
        clear_manager_state(user["vk_id"])
        await _show_salary(message, user, get_keyboard_fn)
        return

    if text == BUTTON_MY_SHIFTS.lower():
        clear_manager_state(user["vk_id"])
        await _show_shifts_month_choice(message, user)
        return

    if payload and payload.get("type") == PAYLOAD_TYPE_SELECT_MONTH:
        clear_manager_state(user["vk_id"])
        await _show_shifts_for_month(message, user, payload["month"], get_keyboard_fn)
        return

    # =========================================================
    # MANAGER FSM FLOW
    # =========================================================
    if manager_state:
        await _handle_manager_state(message, user, text, payload, manager_state, get_keyboard_fn)
        return

    await answer_message(message, "Команда не распознана.", keyboard=get_keyboard_fn(user))


async def _handle_manager_state(message: Message, user: dict, text: str, payload: dict, 
                                manager_state: dict, get_keyboard_fn):
    """Обработка FSM состояний менеджера."""

    step = manager_state["step"]
    action = manager_state["action"]

    if payload and payload.get("type") == PAYLOAD_TYPE_MANAGER_PAGE:
        await _show_manager_page(message, manager_state, payload)
        return

    # =====================================================
    # CHOOSE POSITION (для change_rate, adjustment, change_role, employee CRUD)
    # =====================================================
    if step == "choose_position" and payload and payload.get("type") == PAYLOAD_TYPE_MANAGER_POSITION:
        manager_state["data"]["position_id"] = payload["id"]

        if action == ACTION_ADD_EMPLOYEE:
            manager_state["step"] = "input_employee_name"
            save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])
            await answer_message(message, "Введите ФИО сотрудника:", keyboard=get_cancel_keyboard())
            return

        manager_state["step"] = "choose_employee"
        save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])
        employees = get_employees_by_position(payload["id"])
        await answer_message(message, "Выберите сотрудника:", keyboard=get_manager_employees_keyboard(employees))
        return

    # =====================================================
    # CHOOSE MONTH (для team_salary)
    # =====================================================
    if step == "choose_month" and payload and payload.get("type") == PAYLOAD_TYPE_MANAGER_MONTH:
        manager_state["data"]["month"] = payload["month"]
        manager_state["step"] = "choose_period"
        save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])
        await _show_salary_period_choice(message)
        return

    # =====================================================
    # CHOOSE PERIOD (для team_salary)
    # =====================================================
    if step == "choose_period" and payload and payload.get("type") == PAYLOAD_TYPE_MANAGER_PERIOD:
        month = manager_state["data"]["month"]
        period = payload["period"]
        response = _build_team_salary_report(month, period)

        clear_manager_state(user["vk_id"])
        await answer_message(message, response, keyboard=get_keyboard_fn(user))
        return

    # =====================================================
    # CHOOSE EMPLOYEE
    # =====================================================
    if step == "choose_employee" and payload and payload.get("type") == PAYLOAD_TYPE_MANAGER_EMPLOYEE:
        manager_state["data"]["employee_id"] = payload["id"]
        save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])

        if action == ACTION_CHANGE_RATE:
            manager_state["step"] = "input_rate"
            save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])
            await answer_message(message, "Введите новую ставку для этой позиции:", keyboard=get_cancel_keyboard())
            return

        if action == ACTION_ADJUSTMENT:
            manager_state["step"] = "choose_adjustment_type"
            save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])
            await answer_message(message, "Выберите тип:", keyboard=get_adjustment_type_keyboard())
            return

        if action == ACTION_CHANGE_ROLE:
            manager_state["step"] = "choose_role"
            save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])
            await answer_message(message, "Выберите новую роль:", keyboard=get_roles_keyboard())
            return

        if action == ACTION_DELETE_EMPLOYEE:
            employee = get_employee_by_id(payload["id"])
            manager_state["data"]["employee_name"] = employee["name"] if employee else "сотрудника"
            manager_state["step"] = "confirm"
            save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])

            await answer_message(message, 
                f"Удалить сотрудника {manager_state['data']['employee_name']}?",
                keyboard=get_confirm_keyboard()
            )
            return

    # =====================================================
    # ADD EMPLOYEE FLOW
    # =====================================================
    if action == ACTION_ADD_EMPLOYEE and step == "input_employee_name":
        if len(text.strip()) < 3:
            await answer_message(message, "Введите полное ФИО сотрудника")
            return

        manager_state["data"]["employee_name"] = message.text.strip()
        manager_state["step"] = "input_employee_vk_id"
        save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])
        await answer_message(message, "Введите VK ID сотрудника числом:", keyboard=get_cancel_keyboard())
        return

    if action == ACTION_ADD_EMPLOYEE and step == "input_employee_vk_id":
        try:
            employee_vk_id = int(text)
        except ValueError:
            await answer_message(message, "VK ID должен быть числом")
            return

        if employee_vk_id <= 0:
            await answer_message(message, "VK ID должен быть больше 0")
            return

        manager_state["data"]["employee_vk_id"] = employee_vk_id
        manager_state["step"] = "choose_role"
        save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])
        await answer_message(message, "Выберите роль сотрудника:", keyboard=get_roles_keyboard())
        return

    if action == ACTION_ADD_EMPLOYEE and step == "choose_role" and payload and payload.get("type") == PAYLOAD_TYPE_MANAGER_ROLE:
        manager_state["data"]["new_role"] = payload["role"]
        manager_state["step"] = "confirm"
        save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])

        await answer_message(message, 
            f"Добавить сотрудника {manager_state['data']['employee_name']}?",
            keyboard=get_confirm_keyboard()
        )
        return

    # =====================================================
    # CHANGE RATE FLOW
    # =====================================================
    if action == ACTION_CHANGE_RATE and step == "input_rate":
        try:
            rate_value = float(text)
        except ValueError:
            await answer_message(message, "Введите числовую ставку")
            return

        if rate_value <= 0:
            await answer_message(message, "Ставка должна быть больше 0")
            return

        manager_state["data"]["new_rate"] = rate_value
        manager_state["step"] = "confirm"
        save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])

        await answer_message(message, 
            f"Подтвердить изменение ставки на {rate_value}?",
            keyboard=get_confirm_keyboard()
        )
        return

    # =====================================================
    # ADJUSTMENT (BONUS/PENALTY) FLOW
    # =====================================================
    if action == ACTION_ADJUSTMENT and step == "choose_adjustment_type" and payload and payload.get("type") == PAYLOAD_TYPE_ADJUSTMENT_TYPE:
        manager_state["data"]["adjustment_type"] = payload["value"]
        manager_state["step"] = "input_amount"
        save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])
        await answer_message(message, "Введите сумму (положительное число):", keyboard=get_cancel_keyboard())
        return

    if action == ACTION_ADJUSTMENT and step == "input_amount":
        try:
            amount = float(text)
        except ValueError:
            await answer_message(message, "Введите число")
            return

        if amount <= 0:
            await answer_message(message, "Сумма должна быть больше 0")
            return

        manager_state["data"]["amount"] = amount
        manager_state["step"] = "input_reason"
        save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])
        await answer_message(message, "Введите причину бонуса / штрафа:", keyboard=get_cancel_keyboard())
        return

    if action == ACTION_ADJUSTMENT and step == "input_reason":
        manager_state["data"]["reason"] = text
        manager_state["step"] = "confirm"
        save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])

        await answer_message(message, "Подтвердить операцию?", keyboard=get_confirm_keyboard())
        return

    # =====================================================
    # CHANGE ROLE FLOW
    # =====================================================
    if action == ACTION_CHANGE_ROLE and step == "choose_role" and payload and payload.get("type") == PAYLOAD_TYPE_MANAGER_ROLE:
        manager_state["data"]["new_role"] = payload["role"]
        manager_state["step"] = "confirm"
        save_manager_state(user["vk_id"], manager_state["step"], manager_state["action"], manager_state["data"])

        await answer_message(message, 
            f"Подтвердить смену роли на {payload['role']}?",
            keyboard=get_confirm_keyboard()
        )
        return

    # =====================================================
    # CONFIRM ACTIONS
    # =====================================================
    if step == "confirm":
        if text == RESPONSE_YES:
            if action == ACTION_CHANGE_RATE:
                employee_id = manager_state["data"]["employee_id"]
                employee = get_employee_by_id(employee_id)
                update_position_rate(employee["position_id"], manager_state["data"]["new_rate"])
                await answer_message(message, "Ставка обновлена ✔", keyboard=get_keyboard_fn(user))

            elif action == ACTION_ADJUSTMENT:
                employee_id = manager_state["data"]["employee_id"]
                amount = manager_state["data"]["amount"]
                if manager_state["data"]["adjustment_type"] == ADJUSTMENT_PENALTY:
                    amount = -amount
                add_adjustment(
                    employee_id=employee_id,
                    amount=amount,
                    adjustment_type=manager_state["data"]["adjustment_type"],
                    reason=manager_state["data"]["reason"],
                    adjustment_date=str(datetime.datetime.now().date())
                )
                await answer_message(message, "Бонус/штраф добавлен ✔", keyboard=get_keyboard_fn(user))

            elif action == ACTION_CHANGE_ROLE:
                employee_id = manager_state["data"]["employee_id"]
                update_employee_role(employee_id, manager_state["data"]["new_role"])
                await answer_message(message, "Роль сотруднику изменена ✔", keyboard=get_keyboard_fn(user))

            elif action == ACTION_DELETE_EMPLOYEE:
                employee_id = manager_state["data"]["employee_id"]
                deactivate_employee(employee_id)
                await answer_message(message, "Сотрудник удалён ✔", keyboard=get_keyboard_fn(user))

            elif action == ACTION_ADD_EMPLOYEE:
                add_employee(
                    vk_id=manager_state["data"]["employee_vk_id"],
                    name=manager_state["data"]["employee_name"],
                    role=manager_state["data"]["new_role"],
                    position_id=manager_state["data"]["position_id"],
                )
                await answer_message(message, "Сотрудник добавлен ✔", keyboard=get_keyboard_fn(user))

            clear_manager_state(user["vk_id"])
            return

        if text == RESPONSE_NO:
            clear_manager_state(user["vk_id"])
            await answer_message(message, "Отменено", keyboard=get_keyboard_fn(user))
            return

    await answer_message(message, 
        "Продолжите действие или нажмите «Отмена».",
        keyboard=get_cancel_keyboard()
    )


async def _start_team_salary_flow(message: Message, user: dict):
    """Инициировать просмотр ЗП сотрудников."""
    start_manager_action(user["vk_id"], ACTION_TEAM_SALARY)

    current_month = datetime.datetime.now().strftime("%Y-%m")
    prev_month = (datetime.datetime.now().replace(day=1) - datetime.timedelta(days=1)).strftime("%Y-%m")

    kb = Keyboard(inline=True)
    kb.add(Text(f"Текущий ({current_month})", payload={
        "type": PAYLOAD_TYPE_MANAGER_MONTH,
        "month": current_month
    }))
    kb.add(Text(f"Прошлый ({prev_month})", payload={
        "type": PAYLOAD_TYPE_MANAGER_MONTH,
        "month": prev_month
    }))

    await answer_message(message, "Выберите месяц:", keyboard=kb.get_json())


async def _show_salary_period_choice(message: Message):
    """Показать выбор периода выплаты."""
    kb = Keyboard(inline=True)
    kb.add(Text("20 число", payload={
        "type": PAYLOAD_TYPE_MANAGER_PERIOD,
        "period": "first_half"
    }))
    kb.add(Text("5 число", payload={
        "type": PAYLOAD_TYPE_MANAGER_PERIOD,
        "period": "second_half"
    }))

    await answer_message(message, "Выберите период выплаты:", keyboard=kb.get_json())


def _build_team_salary_report(month: str, period: str) -> str:
    """Сформировать ведомость зарплаты сотрудников за выбранный период."""
    employees = get_all_employees()
    period_label = "20 число" if period == "first_half" else "5 число"

    response = f"ЗП сотрудников за {month}, выплата {period_label}:\n\n"

    total_salary = 0

    for emp in employees:
        shifts = get_shifts_by_employee_month(emp["id"], month)
        adjustments = get_adjustments_by_employee_month(emp["id"], month)
        row = calculate_salary_breakdown(emp, shifts, emp["payment_type"], period, adjustments)

        total_salary += row["total"]

        response += f"{emp['name']}\n"
        response += f"{format_money(row['total'])}\n\n"

    response += f"Итого\n{format_money(total_salary)}"
    return response


async def _start_change_rate_flow(message: Message, user: dict):
    """Инициировать изменение ставки."""
    start_manager_action(user["vk_id"], ACTION_CHANGE_RATE)
    positions = get_all_positions()
    await answer_message(message, "Выберите должность:", keyboard=get_positions_keyboard(positions))


async def _start_adjustment_flow(message: Message, user: dict):
    """Инициировать добавление бонуса/штрафа."""
    start_manager_action(user["vk_id"], ACTION_ADJUSTMENT)
    positions = get_all_positions()
    await answer_message(message, "Выберите должность:", keyboard=get_positions_keyboard(positions))


async def _start_change_role_flow(message: Message, user: dict):
    """Инициировать изменение роли."""
    start_manager_action(user["vk_id"], ACTION_CHANGE_ROLE)
    positions = get_all_positions()
    await answer_message(message, "Выберите должность:", keyboard=get_positions_keyboard(positions))


async def _start_add_employee_flow(message: Message, user: dict):
    """Инициировать добавление сотрудника."""
    start_manager_action(user["vk_id"], ACTION_ADD_EMPLOYEE)
    positions = get_all_positions()
    await answer_message(message, "Выберите должность нового сотрудника:", keyboard=get_positions_keyboard(positions))


async def _start_delete_employee_flow(message: Message, user: dict):
    """Инициировать удаление сотрудника."""
    start_manager_action(user["vk_id"], ACTION_DELETE_EMPLOYEE)
    positions = get_all_positions()
    await answer_message(message, "Выберите должность сотрудника:", keyboard=get_positions_keyboard(positions))


async def _show_manager_page(message: Message, manager_state: dict, payload: dict):
    """Показать следующую страницу списка в менеджерском сценарии."""
    list_name = payload.get("list")
    page = int(payload.get("page", 0))

    if list_name == "positions":
        await answer_message(message, 
            "Выберите должность:",
            keyboard=get_positions_keyboard(get_all_positions(), page),
        )
        return

    if list_name == "employees":
        position_id = manager_state["data"].get("position_id")
        if not position_id:
            await answer_message(message, "Сначала выберите должность.")
            return

        employees = get_employees_by_position(position_id)
        await answer_message(message, 
            "Выберите сотрудника:",
            keyboard=get_manager_employees_keyboard(employees, page),
        )
        return
