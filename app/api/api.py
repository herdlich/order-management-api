from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.exception_handlers import register_exception_handlers
from app.exceptions.base import UnauthorizedError
from app.features.carts import router as cart
from app.features.orders import router as order
from app.features.products import router as product
from app.features.users import admin_router as admin_user
from app.features.users import router as user

app = FastAPI(
    title="Order Management API",
    version="beta",
    swagger_ui_parameters={"persistAuthorization": True}
)

register_exception_handlers(app)


@app.exception_handler(UnauthorizedError)
def unauthorized_handler(
    _request: Request,
    _exc: UnauthorizedError,
):
    return JSONResponse(
        status_code=401,
        content={"detail": "Unauthorized"},
        headers={"WWW-Authenticate": "Bearer"},
    )

app.include_router(user.router)
app.include_router(product.router)
app.include_router(cart.router)
app.include_router(order.router)
app.include_router(admin_user.router)