from vkbottle import Keyboard, Text, KeyboardButtonColor


def get_user_keyboard():
    keyboard = (
        Keyboard(one_time=False, inline=False)
        .add(Text("Мой профиль"), color=KeyboardButtonColor.PRIMARY)
        .add(Text("Моя ЗП"), color=KeyboardButtonColor.SECONDARY)
        .row()
        .add(Text("Мои смены"), color=KeyboardButtonColor.PRIMARY)
        .get_json()
    )

    return keyboard