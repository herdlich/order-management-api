from enum import Enum

from app.exceptions.base import InvalidStatusTransitionError


def validate_status_transition(
    current_status,
    target_status,
    transitions: dict[Enum, set[Enum]],
):
    allowed = transitions.get(current_status, set())

    if target_status not in allowed:
        raise InvalidStatusTransitionError


class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
    ORDER_MANAGER = "order_manager"
    PRODUCT_MANAGER = "product_manager"    


class ProductStatus(str, Enum):
    IN_STOCK = "in_stock"
    OUT_OF_STOCK = "out_of_stock"
    ARCHIVED = "archived"


class OrderStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"
    COMPLETED = "completed"