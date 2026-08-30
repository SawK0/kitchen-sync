import enum


class StaffRole(str, enum.Enum):
    admin = "admin"
    waiter = "waiter"
    chef = "chef"


class OrderStatus(str, enum.Enum):
    pending = "pending"
    confirmed = "confirmed"
    preparing = "preparing"
    ready = "ready"
    served = "served"
    completed = "completed"
    cancelled = "cancelled"


class TableSessionStatus(str, enum.Enum):
    active = "active"
    paid = "paid"
    closed = "closed"
    expired = "expired"
