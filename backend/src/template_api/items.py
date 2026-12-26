from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from template_api.item_model import Item as ItemRow
from template_api.schemas import Item


class ItemError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


@dataclass(frozen=True)
class ItemCreateData:
    title: str
    notes: str | None = None


@dataclass(frozen=True)
class ItemUpdateData:
    title: str | None = None
    notes: str | None = None
    update_notes: bool = False


def _to_schema(row: ItemRow) -> Item:
    return Item(
        id=row.id,
        title=row.title,
        notes=row.notes,
        created_at=row.created_at.isoformat(),
    )


def list_items(session: Session, *, user_id: int) -> list[Item]:
    rows = session.scalars(
        select(ItemRow).where(ItemRow.user_id == user_id).order_by(ItemRow.id.desc())
    ).all()
    return [_to_schema(row) for row in rows]


def get_item(session: Session, *, item_id: int, user_id: int) -> Item:
    row = session.get(ItemRow, item_id)
    if row is None or row.user_id != user_id:
        raise ItemError("Запись не найдена", status_code=404)
    return _to_schema(row)


def create_item(session: Session, *, user_id: int, data: ItemCreateData) -> Item:
    title = data.title.strip()
    if not title:
        raise ItemError("Название обязательно")
    notes = data.notes.strip() if data.notes else None
    row = ItemRow(user_id=user_id, title=title, notes=notes or None)
    session.add(row)
    session.commit()
    session.refresh(row)
    return _to_schema(row)


def update_item(
    session: Session,
    *,
    item_id: int,
    user_id: int,
    data: ItemUpdateData,
) -> Item:
    row = session.get(ItemRow, item_id)
    if row is None or row.user_id != user_id:
        raise ItemError("Запись не найдена", status_code=404)
    if data.title is not None:
        title = data.title.strip()
        if not title:
            raise ItemError("Название обязательно")
        row.title = title
    if data.update_notes:
        notes = data.notes.strip() if data.notes else None
        row.notes = notes or None
    session.add(row)
    session.commit()
    session.refresh(row)
    return _to_schema(row)


def delete_item(session: Session, *, item_id: int, user_id: int) -> None:
    row = session.get(ItemRow, item_id)
    if row is None or row.user_id != user_id:
        raise ItemError("Запись не найдена", status_code=404)
    session.delete(row)
    session.commit()
