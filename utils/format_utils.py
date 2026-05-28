def format_money(value: float) -> str:
    """Форматирует сумму в рублях для сообщений бота."""
    rounded = round(value or 0)
    return f"{rounded:,}".replace(",", " ") + " ₽"


def format_number(value: float) -> str:
    """Форматирует обычное число без лишних нулей."""
    if value is None:
        return "0"
    if float(value).is_integer():
        return str(int(value))
    return f"{value:.2f}".rstrip("0").rstrip(".")
