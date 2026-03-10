from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from .. import models
from ..dependencies import get_current_user, get_db
from ..templates import templates

router = APIRouter(prefix="/books", tags=["books"])


@router.get("", response_class=HTMLResponse)
def list_books(
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
) -> HTMLResponse:
    # Show the current user's favorite books list.
    books = (
        db.query(models.Book)
        .filter(models.Book.owner_id == current_user.id)
        .order_by(models.Book.id.desc())
        .all()
    )
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "user": current_user,
            "books": books,
        },
    )


@router.post("/add")
def add_book(
    request: Request,
    title: str = Form(...),
    author: str = Form(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
) -> RedirectResponse:
    # Add a new book to the current user's list.
    book = models.Book(title=title, author=author, owner_id=current_user.id)
    db.add(book)
    db.commit()

    return RedirectResponse(url="/books", status_code=status.HTTP_303_SEE_OTHER)
