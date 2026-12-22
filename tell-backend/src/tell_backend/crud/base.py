"""Generic data access for records that belong to a user."""

from typing import Any

from sqlmodel import Session, SQLModel, select


def _values(data: SQLModel | dict[str, Any], partial: bool = False) -> dict[str, Any]:
    if isinstance(data, SQLModel):
        return data.model_dump(exclude_unset=partial)
    return dict(data)


class OwnedRepository[ModelT: SQLModel]:
    """CRUD for a table with `id` and `user_id` columns. A user never sees another user's rows."""

    def __init__(self, model: type[ModelT]):
        self.model = model

    def get(self, session: Session, user_id: str, id: str) -> ModelT | None:
        obj = session.get(self.model, id)
        return obj if obj is not None and obj.user_id == user_id else None  # type: ignore[attr-defined]

    def list(self, session: Session, user_id: str, *where: Any, order_by: Any = None) -> list[ModelT]:
        q = select(self.model).where(self.model.user_id == user_id, *where)  # type: ignore[attr-defined]
        if order_by is not None:
            q = q.order_by(order_by)
        return list(session.exec(q).all())

    def build(self, user_id: str, data: SQLModel | dict[str, Any]) -> ModelT:
        """A new, unsaved row (to add several in one commit)."""
        return self.model(**_values(data), user_id=user_id)

    def create(self, session: Session, user_id: str, data: SQLModel | dict[str, Any]) -> ModelT:
        return self.save(session, self.build(user_id, data))

    def update(self, session: Session, obj: ModelT, data: SQLModel | dict[str, Any]) -> ModelT:
        """Apply the fields that were sent (PATCH semantics)."""
        obj.sqlmodel_update(_values(data, partial=True))
        return self.save(session, obj)

    def save(self, session: Session, obj: ModelT) -> ModelT:
        session.add(obj)
        session.commit()
        session.refresh(obj)
        return obj

    def delete(self, session: Session, obj: ModelT) -> None:
        session.delete(obj)
        session.commit()
