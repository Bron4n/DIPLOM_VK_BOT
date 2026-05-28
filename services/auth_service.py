from repositories.employee_repo import get_employee_by_vk_id


def authenticate(vk_id: int):
    employee = get_employee_by_vk_id(vk_id)

    if not employee:
        return None

    if employee["is_active"] == 0:
        return None

    return employee