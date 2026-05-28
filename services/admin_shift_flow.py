from repositories.shift_repo import add_shift
from repositories.employee_repo import get_all_employees
from repositories.position_repo import get_all_positions
from repositories.state_repo import (
    save_admin_state,
    get_admin_state,
    clear_admin_state as clear_admin_state_db
)


class AdminState:
    """Wrapper для управления состоянием админа с автосохранением в БД"""
    
    def __init__(self, vk_id: int):
        self.vk_id = vk_id
        self._step = None
        self._data = {}
        
    def load_from_db(self):
        """Загружает состояние из БД"""
        state = get_admin_state(self.vk_id)
        if state:
            self._step = state["step"]
            self._data = state["data"]
            return True
        return False
    
    @property
    def step(self):
        return self._step
    
    @step.setter
    def step(self, value):
        self._step = value
        self._save()
    
    @property
    def data(self):
        return self._data
    
    @data.setter
    def data(self, value):
        self._data = value
        self._save()
    
    def _save(self):
        """Сохраняет текущее состояние в БД"""
        if self._step is not None:
            save_admin_state(self.vk_id, self._step, self._data)
    
    def to_dict(self):
        return {
            "step": self._step,
            "data": self._data
        }


def start_add_shift(vk_id):
    """Начинает процесс добавления смены"""
    save_admin_state(vk_id, "choose_position", {})


def start_delete_shift(vk_id):
    """Начинает процесс удаления смены"""
    save_admin_state(vk_id, "delete_choose_position", {})


# -------------------------
# STATE MANAGEMENT
# -------------------------
def get_state(vk_id):
    """Получает состояние админа из БД"""
    return get_admin_state(vk_id)


def clear_state(vk_id):
    """Очищает состояние админа из БД"""
    clear_admin_state_db(vk_id)


# -------------------------
# STEP 1: POSITIONS
# -------------------------
def get_positions_keyboard(positions):
    from vkbottle import Keyboard, Text

    kb = Keyboard(inline=True)

    for pos in positions:
        # исключаем оклад
        if pos["payment_type"] == "fixed":
            continue

        kb.add(Text(pos["name"]))
        kb.row()

    return kb.get_json()


# -------------------------
# STEP 2: EMPLOYEES
# -------------------------
def get_employees_keyboard(employees):
    from vkbottle import Keyboard, Text

    kb = Keyboard(inline=True)

    for emp in employees:
        kb.add(Text(emp["name"]))
        kb.row()

    return kb.get_json()


# -------------------------
# STEP 3: VALIDATION
# -------------------------
def validate_value(payment_type, value):
    if payment_type == "hourly":
        return 0 < value <= 24

    if payment_type == "percent":
        return value >= 500

    return False


# -------------------------
# FINAL STEP: SAVE SHIFT
# -------------------------
def save_shift(data):
    payment_type = data["payment_type"]
    value = data["value"]

    hours = None
    revenue = None

    if payment_type == "hourly":
        hours = value
    elif payment_type == "percent":
        revenue = value

    return add_shift(
        employee_id=data["employee_id"],
        position_id=data["position_id"],
        shift_date=data["date"],
        hours=hours,
        revenue=revenue
    )
