"""
BaseRouter — abstract base for all FastAPI routers in the application.
"""
from abc import ABC, abstractmethod

from fastapi import APIRouter


class BaseRouter(ABC):
    def __init__(self, prefix: str, tags: list[str]):
        self.router = APIRouter(prefix=prefix, tags=tags)
        self.register_routes()

    @abstractmethod
    def register_routes(self) -> None:
        """Concrete routers implement this to bind their endpoints."""
        raise NotImplementedError

    def attach_middleware(self) -> None:
        """Default no-op. Subclasses may override to attach
        router-specific middleware/dependencies."""
        pass
