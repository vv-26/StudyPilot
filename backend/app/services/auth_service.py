"""
AuthService — registration, login, and JWT verification.
"""
from passlib.context import CryptContext

from app.models.student import StudentModel
from app.repositories.user_repository import UserRepository
from app.infrastructure.jwt_handler import JWTHandler
from app.services.base_service import BaseService


class AuthError(Exception):
    """Raised for authentication/authorization failures."""


class AuthService(BaseService):
    def __init__(self, user_repo: UserRepository, jwt: JWTHandler):
        super().__init__()
        self.user_repo = user_repo
        self.jwt_handler = jwt
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def register(self, email: str, name: str, password: str) -> StudentModel:
        existing = self.user_repo.get_by_email(email)
        if existing is not None:
            raise AuthError("A user with this email already exists.")
        user = StudentModel(
            stu_name=name,
            stu_email=email,
            password_hash=self.hash_password(password),
        )
        return self.user_repo.create(user)

    def login(self, email: str, password: str) -> dict:
        user = self.user_repo.get_by_email(email)
        if user is None or not self.verify_password(password, user.password_hash):
            raise AuthError("Invalid email or password.")
        token = self.jwt_handler.encode({"sub": user.student_id, "email": user.stu_email})
        return {"access_token": token, "token_type": "bearer", "user": user}

    def verify_token(self, token: str) -> str:
        """Decode the token and return the student_id (sub claim)."""
        try:
            payload = self.jwt_handler.decode(token)
        except Exception as exc:
            raise AuthError("Invalid or expired token.") from exc
        sub = payload.get("sub")
        if not sub:
            raise AuthError("Token missing subject claim.")
        return sub

    def hash_password(self, plain: str) -> str:
        return self.pwd_context.hash(plain)

    def verify_password(self, plain: str, hashed: str) -> bool:
        return self.pwd_context.verify(plain, hashed)
