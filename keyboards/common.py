from vkbottle import Keyboard, KeyboardButtonColor, Text

from constants import BUTTON_CANCEL


def get_cancel_keyboard():
    return (
        Keyboard(inline=True)
        .add(Text(BUTTON_CANCEL), color=KeyboardButtonColor.NEGATIVE)
        .get_json()
    )


def get_confirm_keyboard():
    return (
        Keyboard(inline=True)
        .add(Text("ДА"), color=KeyboardButtonColor.POSITIVE)
        .add(Text("НЕТ"), color=KeyboardButtonColor.NEGATIVE)
        .get_json()
    )
