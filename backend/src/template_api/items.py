from sqlalchemy import select
from sqlalchemy.orm import Session

from template_api.item_model import Item as ItemRow
from template_api.schemas import Item, ItemCreate, ItemUpdate


class ItemError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


def list_items(session: Session, *, user_id: int) -> list[Item]:
    rows = session.scalars(
        select(ItemRow).where(ItemRow.user_id == user_id).order_by(ItemRow.id.desc())
    ).all()
    return [Item.model_validate(row) for row in rows]


def get_item(session: Session, *, item_id: int, user_id: int) -> Item:
    row = session.get(ItemRow, item_id)
    if row is None or row.user_id != user_id:
        raise ItemError("Запись не найдена", status_code=404)
    return Item.model_validate(row)


def create_item(session: Session, *, user_id: int, data: ItemCreate) -> Item:
    row = ItemRow(user_id=user_id, title=data.title, notes=data.notes)
    session.add(row)
    session.commit()
    session.refresh(row)
    return Item.model_validate(row)


def update_item(
    session: Session,
    *,
    item_id: int,
    user_id: int,
    data: ItemUpdate,
) -> Item:
    row = session.get(ItemRow, item_id)
    if row is None or row.user_id != user_id:
        raise ItemError("Запись не найдена", status_code=404)
    if data.title is not None:
        row.title = data.title
    if "notes" in data.model_fields_set:
        row.notes = data.notes
    session.add(row)
    session.commit()
    session.refresh(row)
    return Item.model_validate(row)


def delete_item(session: Session, *, item_id: int, user_id: int) -> None:
    row = session.get(ItemRow, item_id)
    if row is None or row.user_id != user_id:
        raise ItemError("Запись не найдена", status_code=404)
    session.delete(row)
    session.commit()
