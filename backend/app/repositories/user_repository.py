"""
UserRepository — data access for StudentModel.
"""
from typing import Optional

from sqlalchemy.orm import Session

from app.models.student import StudentModel
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[StudentModel]):
    model = StudentModel

    def __init__(self, session: Session):
        super().__init__(session)

    def get_by_email(self, email: str) -> Optional[StudentModel]:
        return (
            self.session.query(StudentModel)
            .filter(StudentModel.stu_email == email)
            .first()
        )

    def search(self, name_contains: Optional[str] = None) -> list[StudentModel]:
        query = self.session.query(StudentModel)
        if name_contains:
            query = query.filter(StudentModel.stu_name.ilike(f"%{name_contains}%"))
        return query.all()
