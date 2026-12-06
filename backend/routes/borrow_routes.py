from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import User, Item, BorrowRequest
from auth import get_current_user
from schemas import BorrowDecision

from datetime import datetime

router = APIRouter(
    prefix="/borrow-requests",
    tags=["Borrowing and Returns"]
)


# 1. SEND BORROWING REQUEST
@router.post("/{item_id}")
def create_request(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    item = db.query(Item).filter(
        Item.id == item_id
    ).first()

    if not item:
        raise HTTPException(404, "Item not found")

    if item.owner_id == current_user.id:
        raise HTTPException(
            400,
            "You cannot borrow your own item"
        )

    if item.availability != "Available":
        raise HTTPException(
            400,
            "This item is not available"
        )

    existing_request = db.query(BorrowRequest).filter(
        BorrowRequest.item_id == item_id,
        BorrowRequest.borrower_id == current_user.id,
        BorrowRequest.status == "Pending"
    ).first()

    if existing_request:
        raise HTTPException(
            400,
            "You already have a pending request"
        )

    new_request = BorrowRequest(
        item_id=item_id,
        borrower_id=current_user.id
    )

    db.add(new_request)
    db.commit()
    db.refresh(new_request)

    return {
        "message": "Borrowing request submitted",
        "request_id": new_request.id,
        "status": new_request.status
    }


# 2. VIEW MY BORROWING REQUESTS
@router.get("/my")
def my_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    requests = db.query(BorrowRequest).filter(
        BorrowRequest.borrower_id == current_user.id
    ).all()

    return requests


# 3. VIEW REQUESTS RECEIVED BY ITEM OWNER
@router.get("/received")
def received_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    requests = db.query(BorrowRequest).join(
        Item,
        BorrowRequest.item_id == Item.id
    ).filter(
        Item.owner_id == current_user.id
    ).all()

    return requests


# 4. ACCEPT OR REJECT REQUEST
@router.patch("/{request_id}/decision")
def decide_request(
    request_id: int,
    decision: BorrowDecision,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    borrow_request = db.query(BorrowRequest).filter(
        BorrowRequest.id == request_id
    ).first()

    if not borrow_request:
        raise HTTPException(404, "Request not found")

    item = db.query(Item).filter(
        Item.id == borrow_request.item_id
    ).first()

    if item.owner_id != current_user.id:
        raise HTTPException(
            403,
            "Only the item owner can decide"
        )

    if borrow_request.status != "Pending":
        raise HTTPException(
            400,
            "This request has already been processed"
        )

    if decision.status not in ["Approved", "Rejected"]:
        raise HTTPException(
            400,
            "Status must be Approved or Rejected"
        )

    if decision.status == "Approved":

        if item.availability != "Available":
            raise HTTPException(
                400,
                "Item is no longer available"
            )

        item.availability = "Borrowed"

    borrow_request.status = decision.status

    db.commit()

    return {
        "message": f"Request {decision.status.lower()} successfully"
    }


# 5. RETURN BORROWED ITEM
@router.post("/{request_id}/return")
def return_item(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    borrow_request = db.query(BorrowRequest).filter(
        BorrowRequest.id == request_id
    ).first()

    if not borrow_request:
        raise HTTPException(404, "Request not found")

    if borrow_request.borrower_id != current_user.id:
        raise HTTPException(
            403,
            "Only the borrower can return this item"
        )

    if borrow_request.status != "Approved":
        raise HTTPException(
            400,
            "This item cannot be returned"
        )

    item = db.query(Item).filter(
        Item.id == borrow_request.item_id
    ).first()

    borrow_request.status = "Returned"
    borrow_request.return_date = datetime.utcnow()

    item.availability = "Available"

    db.commit()

    return {
        "message": "Item returned successfully",
        "return_date": borrow_request.return_date
    }
