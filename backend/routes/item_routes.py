from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import Item
from schemas import ItemCreate, ItemUpdate, ItemResponse
from auth import get_current_user
from models import User

router = APIRouter(
    prefix="/items",
    tags=["Item Management"]
)


# 1. ADD NEW ITEM
@router.post("/", response_model=ItemResponse)
def add_item(
    item: ItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    new_item = Item(
        name=item.name,
        description=item.description,
        category=item.category,
        owner_id=current_user.id
    )

    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    return new_item


# 2. VIEW ALL AVAILABLE ITEMS
@router.get("/", response_model=List[ItemResponse])
def get_items(db: Session = Depends(get_db)):

    items = db.query(Item).filter(
        Item.availability == "Available"
    ).all()

    return items


# 3. VIEW MY ITEMS
@router.get("/my", response_model=List[ItemResponse])
def get_my_items(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    items = db.query(Item).filter(
        Item.owner_id == current_user.id
    ).all()

    return items


# 4. SEARCH ITEMS
@router.get("/search", response_model=List[ItemResponse])
def search_items(
    keyword: str,
    db: Session = Depends(get_db)
):

    items = db.query(Item).filter(
        Item.availability == "Available",
        Item.name.ilike(f"%{keyword}%")
    ).all()

    return items


# 5. UPDATE ITEM
@router.put("/{item_id}", response_model=ItemResponse)
def update_item(
    item_id: int,
    item: ItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    existing_item = db.query(Item).filter(
        Item.id == item_id
    ).first()

    if not existing_item:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )

    if existing_item.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot update someone else's item"
        )

    update_data = item.dict(exclude_unset=True)

    for key, value in update_data.items():
        setattr(existing_item, key, value)

    db.commit()
    db.refresh(existing_item)

    return existing_item


# 6. DELETE ITEM
@router.delete("/{item_id}")
def delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    existing_item = db.query(Item).filter(
        Item.id == item_id
    ).first()

    if not existing_item:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )

    if existing_item.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot delete someone else's item"
        )

    db.delete(existing_item)
    db.commit()

    return {
        "message": "Item deleted successfully"
    }
