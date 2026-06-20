"""
Shared utilities for ORM models.
"""
import uuid


def generate_uuid() -> str:
    """Generate a string UUID4 for use as a primary key default."""
    return str(uuid.uuid4())
