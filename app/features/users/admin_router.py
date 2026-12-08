from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import CurrentUser, get_user_service
from app.exceptions.base import NoPermissionError
from app.features.users.schemas import AdminSetRole, SetRoleResponse
from app.features.users.services import UserService

router = APIRouter(prefix="/admin/users", tags=["Admin Users"])

@router.patch("/role", response_model=SetRoleResponse, summary="Set Role")
async def set_role_endpoint(
    data: Annotated[AdminSetRole, Query()],
    current_user: CurrentUser,
    service: Annotated[UserService, Depends(get_user_service)],
):
    try:
        return await service.set_role(current_user, data.user_id, data.role)

    except NoPermissionError:
        raise HTTPException(
            status_code=403,
            detail="You don't have permission to perform this action"
        )