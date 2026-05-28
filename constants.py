# ============================
# ROLES
# ============================
ROLE_ADMIN = "admin"
ROLE_MANAGER = "manager"
ROLE_EMPLOYEE = "employee"

# ============================
# PAYMENT TYPES
# ============================
PAYMENT_HOURLY = "hourly"
PAYMENT_PERCENT = "percent"
PAYMENT_FIXED = "fixed"

# ============================
# USER RESPONSES
# ============================
RESPONSE_YES = "да"
RESPONSE_NO = "нет"
RESPONSE_CANCEL = "отмена"

# ============================
# ACTION TYPES (payload)
# ============================
# Admin payload types
PAYLOAD_TYPE_POSITION = "position"
PAYLOAD_TYPE_EMPLOYEE = "employee"
PAYLOAD_TYPE_DATE = "date"
PAYLOAD_TYPE_DEL_POSITION = "del_position"
PAYLOAD_TYPE_DEL_EMPLOYEE = "del_employee"

# Manager payload types
PAYLOAD_TYPE_MANAGER_MONTH = "manager_month"
PAYLOAD_TYPE_MANAGER_PERIOD = "manager_period"
PAYLOAD_TYPE_MANAGER_POSITION = "manager_position"
PAYLOAD_TYPE_MANAGER_EMPLOYEE = "manager_employee"
PAYLOAD_TYPE_MANAGER_ROLE = "manager_role"
PAYLOAD_TYPE_ADJUSTMENT_TYPE = "adjustment_type"
PAYLOAD_TYPE_SELECT_MONTH = "select_month"
PAYLOAD_TYPE_ADMIN_PAGE = "admin_page"
PAYLOAD_TYPE_MANAGER_PAGE = "manager_page"

# ============================
# MANAGER ACTIONS
# ============================
ACTION_TEAM_SALARY = "team_salary"
ACTION_CHANGE_RATE = "change_rate"
ACTION_ADJUSTMENT = "adjustment"
ACTION_CHANGE_ROLE = "change_role"
ACTION_ADD_EMPLOYEE = "add_employee"
ACTION_DELETE_EMPLOYEE = "delete_employee"

# ============================
# ADJUSTMENT TYPES
# ============================
ADJUSTMENT_BONUS = "bonus"
ADJUSTMENT_PENALTY = "penalty"

# ============================
# KEYBOARD BUTTONS (user input)
# ============================
BUTTON_PROFILE = "мой профиль"
BUTTON_MY_SALARY = "моя зп"
BUTTON_MY_SHIFTS = "мои смены"
BUTTON_TEAM_SALARY = "зп сотрудников"
BUTTON_CHANGE_RATE = "изменить ставку"
BUTTON_BONUS_PENALTY = "бонус/штраф"
BUTTON_CHANGE_ROLE = "изменить роль"
BUTTON_ADD_EMPLOYEE = "добавить сотрудника"
BUTTON_DELETE_EMPLOYEE = "удалить сотрудника"
BUTTON_ADD_SHIFT = "добавить смену"
BUTTON_DELETE_SHIFT = "удалить смену"
BUTTON_CANCEL = "Отмена"

# ============================
# DATE TYPES (payload)
# ============================
DATE_TODAY = "today"
DATE_YESTERDAY = "yesterday"
DATE_DAY_BEFORE = "day_before"
DATE_CUSTOM = "custom"

# ============================
# VALIDATION
# ============================
MIN_REVENUE = 500
MIN_HOURS = 1
MAX_HOURS = 24
MIN_RATE = 0
