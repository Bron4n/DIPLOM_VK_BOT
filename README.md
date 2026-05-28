# VK Salary Bot

Бот ВКонтакте для управления зарплатой сотрудников.

## Требования

- Python 3.8+
- VK API токен

## Установка

1. Клонируйте репозиторий
2. Создайте виртуальное окружение:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
4. Скопируйте `.env.example` в `.env`:
   ```bash
   cp .env.example .env
   ```
5. Добавьте ваш VK_TOKEN в файл `.env`

## Запуск

```bash
python3 bot.py
```

## Роли

- **Admin** — управление сотрудниками и должностями
- **Manager** — управление смены и зарплата команды
- **Employee** — просмотр личной зарплаты
