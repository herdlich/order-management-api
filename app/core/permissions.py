from enum import Enum

from app.enums import UserRole


class Permission(str, Enum):
    CREATE_PRODUCT = "create_product"
    UPDATE_PRODUCT = "update_product"

    CREATE_ORDER = "create_order"
    VIEW_ORDERS = "view_orders"
    CHANGE_ORDER_STATUS = "change_order_status"


ROLE_PERMISSIONS = {
    UserRole.PRODUCT_MANAGER: {
        Permission.CREATE_PRODUCT,
        Permission.UPDATE_PRODUCT
    },
    UserRole.ORDER_MANAGER: {
        Permission.VIEW_ORDERS,
        Permission.CHANGE_ORDER_STATUS,
        Permission.CREATE_ORDER
    },
    UserRole.ADMIN: set(Permission),
}