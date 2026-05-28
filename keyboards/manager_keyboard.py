from vkbottle import Keyboard, Text, KeyboardButtonColor


def get_manager_keyboard():
    return (
        Keyboard(one_time=False, inline=False)
        .add(Text("ЗП сотрудников"), color=KeyboardButtonColor.SECONDARY)
        .row()
        .add(Text("Изменить ставку"), color=KeyboardButtonColor.PRIMARY)
        .add(Text("Бонус/штраф"), color=KeyboardButtonColor.POSITIVE)
        .row()
        .add(Text("Изменить роль"), color=KeyboardButtonColor.NEGATIVE)
        .row()
        .add(Text("Добавить сотрудника"), color=KeyboardButtonColor.POSITIVE)
        .add(Text("Удалить сотрудника"), color=KeyboardButtonColor.NEGATIVE)
        .row()
        .add(Text("Мой профиль"), color=KeyboardButtonColor.PRIMARY)
        .add(Text("Моя ЗП"), color=KeyboardButtonColor.SECONDARY)
        .row()
        .add(Text("Мои смены"), color=KeyboardButtonColor.PRIMARY)
        .get_json()
    )
