"""
AuthRouter — registration, login, current-user, logout endpoints.
"""
from fastapi import Depends, HTTPException, status

from app.routers.base_router import BaseRouter
from app.schemas.auth_schemas import RegisterSchema, LoginSchema, UserResponse, TokenResponse
from app.services.auth_service import AuthService, AuthError
from app.core.dependencies import get_auth_service, get_current_user
from app.models.student import StudentModel


class AuthRouter(BaseRouter):
    def __init__(self):
        super().__init__(prefix="/auth", tags=["Authentication"])

    def register_routes(self) -> None:
        self.router.add_api_route(
            "/register", self.register, methods=["POST"],
            response_model=UserResponse, status_code=status.HTTP_201_CREATED,
        )
        self.router.add_api_route(
            "/login", self.login, methods=["POST"], response_model=TokenResponse,
        )
        self.router.add_api_route(
            "/me", self.me, methods=["GET"], response_model=UserResponse,
        )
        self.router.add_api_route(
            "/logout", self.logout, methods=["POST"], status_code=status.HTTP_204_NO_CONTENT,
        )

    def register(
        self,
        body: RegisterSchema,
        auth_service: AuthService = Depends(get_auth_service),
    ) -> UserResponse:
        try:
            user = auth_service.register(email=body.email, name=body.name, password=body.password)
        except AuthError as exc:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
        return UserResponse.model_validate(user)

    def login(
        self,
        body: LoginSchema,
        auth_service: AuthService = Depends(get_auth_service),
    ) -> TokenResponse:
        try:
            result = auth_service.login(email=body.email, password=body.password)
        except AuthError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
        return TokenResponse(
            access_token=result["access_token"],
            token_type=result["token_type"],
            user=UserResponse.model_validate(result["user"]),
        )

    def me(self, current_user: StudentModel = Depends(get_current_user)) -> UserResponse:
        return UserResponse.model_validate(current_user)

    def logout(self, current_user: StudentModel = Depends(get_current_user)) -> None:
        # JWTs are stateless; logout is a client-side token discard.
        # A token-blacklist could be added here if required.
        return None


auth_router = AuthRouter().router
