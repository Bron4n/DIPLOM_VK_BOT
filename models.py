from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from enum import Enum


# ============================
# ENUMS (типизированные константы)
# ============================
class Role(str, Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    EMPLOYEE = "employee"


class PaymentType(str, Enum):
    HOURLY = "hourly"
    PERCENT = "percent"
    FIXED = "fixed"


class AdjustmentType(str, Enum):
    BONUS = "bonus"
    PENALTY = "penalty"


# ============================
# DATA MODELS
# ============================
@dataclass
class Position:
    """Должность сотрудника"""
    id: int
    name: str
    payment_type: PaymentType
    rate: float


@dataclass
class Employee:
    """Сотрудник системы"""
    id: int
    name: str
    vk_id: int
    role: Role
    position_id: int
    position_name: str
    payment_type: PaymentType
    rate: Optional[float] = None
    is_active: int = 1

    @classmethod
    def from_dict(cls, data: dict) -> "Employee":
        """Конвертация dict в Employee"""
        return cls(
            id=data["id"],
            name=data["name"],
            vk_id=data.get("vk_id", 0),
            role=Role(data["role"]),
            position_id=data.get("position_id", 0),
            position_name=data.get("position_name", ""),
            payment_type=PaymentType(data["payment_type"]),
            rate=data.get("rate"),
            is_active=data.get("is_active", 1),
        )

    def to_dict(self) -> dict:
        """Конвертация Employee в dict"""
        return {
            "id": self.id,
            "name": self.name,
            "vk_id": self.vk_id,
            "role": self.role.value,
            "position_id": self.position_id,
            "position_name": self.position_name,
            "payment_type": self.payment_type.value,
            "rate": self.rate,
            "is_active": self.is_active,
        }


@dataclass
class Shift:
    """Смена сотрудника"""
    id: int
    employee_id: int
    position_id: int
    shift_date: str  # "YYYY-MM-DD"
    hours: Optional[float] = None
    revenue: Optional[float] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Shift":
        """Конвертация dict в Shift"""
        return cls(
            id=data["id"],
            employee_id=data["employee_id"],
            position_id=data["position_id"],
            shift_date=data["shift_date"],
            hours=data.get("hours"),
            revenue=data.get("revenue"),
        )

    def to_dict(self) -> dict:
        """Конвертация Shift в dict"""
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "position_id": self.position_id,
            "shift_date": self.shift_date,
            "hours": self.hours,
            "revenue": self.revenue,
        }


@dataclass
class Adjustment:
    """Бонус или штраф сотруднику"""
    id: int
    employee_id: int
    adjustment_date: str  # "YYYY-MM-DD"
    amount: float
    adjustment_type: AdjustmentType
    reason: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Adjustment":
        """Конвертация dict в Adjustment"""
        return cls(
            id=data["id"],
            employee_id=data["employee_id"],
            adjustment_date=data["adjustment_date"],
            amount=data["amount"],
            adjustment_type=AdjustmentType(data["type"]),
            reason=data.get("reason"),
        )

    def to_dict(self) -> dict:
        """Конвертация Adjustment в dict"""
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "adjustment_date": self.adjustment_date,
            "amount": self.amount,
            "type": self.adjustment_type.value,
            "reason": self.reason,
        }


@dataclass
class Salary:
    """Рассчитанная зарплата за период"""
    first_half: float  # Выплата 20-го числа
    second_half: float  # Выплата 5-го числа

    def total(self) -> float:
        """Общая зарплата за месяц"""
        return self.first_half + self.second_half

    def to_dict(self) -> dict:
        """Конвертация в dict"""
        return {
            "first_half": self.first_half,
            "second_half": self.second_half,
            "total": self.total(),
        }
