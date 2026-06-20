"""
BaseService — abstract base for all business-logic services.
Provides shared logging and an error-handling hook.
"""
import logging
from abc import ABC


class BaseService(ABC):
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def on_error(self, exc: Exception, context: str = "") -> None:
        """Default error hook: log the exception. Subclasses may override
        to add custom error handling (e.g. metrics, alerts)."""
        self.logger.error("Error in %s: %s", context or self.__class__.__name__, exc)

    def validate_user_context(self, user_id: str) -> None:
        """Default no-op hook. Subclasses that need per-request user
        validation (e.g. ownership checks) may override this."""
        if not user_id:
            raise ValueError("user_id is required")
