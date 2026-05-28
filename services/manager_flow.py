from vkbottle import Keyboard, Text
from repositories.state_repo import (
    save_manager_state,
    get_manager_state,
    clear_manager_state as clear_manager_state_db
)
from constants import (
    PAYLOAD_TYPE_MANAGER_EMPLOYEE,
    PAYLOAD_TYPE_MANAGER_PAGE,
    PAYLOAD_TYPE_MANAGER_POSITION,
)
from keyboards.pagination import get_paginated_inline_keyboard


def start_manager_action(vk_id, action):
    """Начинает действие менеджера"""
    step = "choose_month" if action == "team_salary" else "choose_position"
    save_manager_state(vk_id, step, action, {})


def get_state(vk_id):
    """Получает состояние менеджера из БД"""
    return get_manager_state(vk_id)


def clear_state(vk_id):
    """Очищает состояние менеджера из БД"""
    clear_manager_state_db(vk_id)


def get_employees_keyboard(employees, page=0):
    items = [dict(employee) for employee in employees]
    keyboard, _, _ = get_paginated_inline_keyboard(
        items,
        page,
        lambda employee: {
            "type": PAYLOAD_TYPE_MANAGER_EMPLOYEE,
            "id": employee["id"],
        },
        lambda next_page: {
            "type": PAYLOAD_TYPE_MANAGER_PAGE,
            "list": "employees",
            "page": next_page,
        },
    )
    return keyboard


def get_positions_keyboard(positions, page=0):
    items = [dict(position) for position in positions]
    keyboard, _, _ = get_paginated_inline_keyboard(
        items,
        page,
        lambda position: {
            "type": PAYLOAD_TYPE_MANAGER_POSITION,
            "id": position["id"],
        },
        lambda next_page: {
            "type": PAYLOAD_TYPE_MANAGER_PAGE,
            "list": "positions",
            "page": next_page,
        },
    )
    return keyboard


def get_roles_keyboard():
    kb = Keyboard(inline=True)
    kb.add(Text("Сотрудник", payload={"type": "manager_role", "role": "employee"}))
    kb.row()
    kb.add(Text("Админ", payload={"type": "manager_role", "role": "admin"}))
    kb.row()
    kb.add(Text("Управляющий", payload={"type": "manager_role", "role": "manager"}))
    return kb.get_json()


def get_adjustment_type_keyboard():
    kb = Keyboard(inline=True)
    kb.add(Text("Бонус", payload={"type": "adjustment_type", "value": "bonus"}))
    kb.row()
    kb.add(Text("Штраф", payload={"type": "adjustment_type", "value": "penalty"}))
    return kb.get_json()
