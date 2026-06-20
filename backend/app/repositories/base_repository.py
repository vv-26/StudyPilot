"""
BaseRepository[T] — generic abstract base providing common CRUD operations
over a SQLAlchemy model. Concrete repositories extend this and add
domain-specific queries.
"""
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Type, Optional

from sqlalchemy.orm import Session

T = TypeVar("T")


class BaseRepository(ABC, Generic[T]):
    """Generic CRUD repository. Subclasses must set `model` and may add
    domain-specific query methods (e.g. `search`)."""

    model: Type[T]

    def __init__(self, session: Session):
        self.session = session

    def create(self, entity: T) -> T:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def get_by_id(self, entity_id: str) -> Optional[T]:
        return self.session.get(self.model, entity_id)

    def get_all(self) -> list[T]:
        return self.session.query(self.model).all()

    def update(self, entity: T) -> T:
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        return entity

    def delete(self, entity_id: str) -> bool:
        entity = self.get_by_id(entity_id)
        if entity is None:
            return False
        self.session.delete(entity)
        self.session.commit()
        return True

    @abstractmethod
    def search(self, **kwargs) -> list[T]:
        """Domain-specific search; each repository defines its own filters."""
        raise NotImplementedError
