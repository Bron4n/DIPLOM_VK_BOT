"""Handlers package - обработчики команд для разных ролей."""

import json
import time
from json import JSONDecodeError
from vkbottle.bot import Message

from services.auth_service import authenticate
from logger import log_error, log_info, log_warning
from keyboards.user_keyboard import get_user_keyboard
from keyboards.admin_keyboard import get_admin_keyboard
from keyboards.manager_keyboard import get_manager_keyboard

from constants import ROLE_ADMIN, ROLE_MANAGER, ROLE_EMPLOYEE

from .admin_handler import handle_admin_message
from .manager_handler import handle_manager_message
from .employee_handler import handle_employee_message
from services.admin_shift_flow import get_state as get_admin_state
from services.manager_flow import get_state as get_manager_state
from utils.message_utils import answer_message


DUPLICATE_CLICK_SECONDS = 5
_recent_messages = {}


def get_keyboard_by_role(user: dict) -> str:
    """Получить клавиатуру по роли пользователя."""
    if user["role"] == ROLE_ADMIN:
        return get_admin_keyboard()
    if user["role"] == ROLE_MANAGER:
        return get_manager_keyboard()
    return get_user_keyboard()


def register_handlers(bot):
    """Регистрировать все обработчики сообщений."""

    @bot.on.message()
    async def handle(message: Message):
        """Главный обработчик сообщений - маршрутизирует по ролям."""

        if not message.text and not message.payload:
            return

        duplicate_key = (message.from_id, message.text, str(message.payload))
        now = time.monotonic()
        last_seen = _recent_messages.get(duplicate_key)
        _recent_messages[duplicate_key] = now
        if last_seen is not None and now - last_seen < DUPLICATE_CLICK_SECONDS:
            log_info(
                f"Ignored duplicate click from VK ID {message.from_id}: "
                f"text={message.text!r}, payload={message.payload!r}"
            )
            return

        log_info(
            f"Incoming message from VK ID {message.from_id}: "
            f"text={message.text!r}, payload={message.payload!r}"
        )

        user = authenticate(message.from_id)
        if not user:
            log_warning(f"Unauthorized VK ID {message.from_id}")
            await answer_message(
                message,
                f"Ваш VK ID {message.from_id} не найден в базе сотрудников."
            )
            return

        text = (message.text or "").lower()
        try:
            if isinstance(message.payload, str) and message.payload:
                payload = json.loads(message.payload)
            elif isinstance(message.payload, dict):
                payload = message.payload
            else:
                payload = None
        except (JSONDecodeError, TypeError):
            log_warning(f"Invalid payload from VK ID {message.from_id}: {message.payload!r}")
            payload = None

        try:
            # =========================================================
            # МАРШРУТИЗАЦИЯ ПО РОЛЯМ
            # =========================================================

            if user["role"] == ROLE_ADMIN:
                await handle_admin_message(message, user, text, payload, get_keyboard_by_role)
                return

            if user["role"] == ROLE_MANAGER:
                await handle_manager_message(message, user, text, payload, get_keyboard_by_role)
                return

            # По умолчанию - обработчик сотрудника
            await handle_employee_message(message, user, text, payload, get_keyboard_by_role)
        except Exception as e:
            log_error("HANDLER_ERROR", f"Failed to handle message from VK ID {message.from_id}", e)
            await answer_message(
                message,
                "Произошла ошибка при обработке команды. Попробуйте еще раз.",
                keyboard=get_keyboard_by_role(user)
            )


__all__ = [
    'register_handlers',
    'get_keyboard_by_role',
    'handle_admin_message',
    'handle_manager_message',
    'handle_employee_message',
]
