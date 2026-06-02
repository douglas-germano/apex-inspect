from __future__ import annotations

from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

ModelT = TypeVar("ModelT")


class Repository(Generic[ModelT]):
    def __init__(self, db: Session, model: type[ModelT]) -> None:
        self.db = db
        self.model = model

    def list(self, limit: int = 100, offset: int = 0) -> list[ModelT]:
        return list(self.db.scalars(select(self.model).offset(offset).limit(limit)))

    def get(self, object_id: int) -> ModelT | None:
        return self.db.get(self.model, object_id)

    def add(self, obj: ModelT) -> ModelT:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, obj: ModelT) -> None:
        self.db.delete(obj)
        self.db.commit()
