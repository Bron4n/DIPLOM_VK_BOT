from vkbottle import Keyboard, Text, KeyboardButtonColor


def get_admin_keyboard():
    return (
        Keyboard(one_time=False, inline=False)
        .add(Text("Добавить смену"), color=KeyboardButtonColor.POSITIVE)
        .add(Text("Удалить смену"), color=KeyboardButtonColor.NEGATIVE)
        .row()
        .add(Text("Мой профиль"), color=KeyboardButtonColor.PRIMARY)
        .add(Text("Моя ЗП"), color=KeyboardButtonColor.SECONDARY)
        .add(Text("Мои смены"), color=KeyboardButtonColor.PRIMARY)
        .get_json()
    )