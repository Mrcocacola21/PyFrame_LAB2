from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session, selectinload

from .. import models
from ..dependencies import get_db, require_admin
from ..templates import templates

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/books", response_class=HTMLResponse)
def admin_books(
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
) -> HTMLResponse:
    # Admin view showing all books and all users for assignment.
    books = (
        db.query(models.Book)
        .options(selectinload(models.Book.owner))
        .order_by(models.Book.id.desc())
        .all()
    )
    users = db.query(models.User).order_by(models.User.username.asc()).all()

    return templates.TemplateResponse(
        "admin_books.html",
        {
            "request": request,
            "user": current_user,
            "books": books,
            "users": users,
        },
    )


@router.post("/books/add")
def admin_add_book(
    title: str = Form(...),
    author: str = Form(...),
    owner_id: int = Form(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
) -> RedirectResponse:
    # Admin can add a book to any user.
    owner = db.query(models.User).filter(models.User.id == owner_id).first()
    if not owner:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    book = models.Book(title=title, author=author, owner_id=owner.id)
    db.add(book)
    db.commit()

    return RedirectResponse(url="/admin/books", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/books/{book_id}/edit", response_class=HTMLResponse)
def edit_book_form(
    book_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
) -> HTMLResponse:
    # Admin edit form for a specific book.
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    users = db.query(models.User).order_by(models.User.username.asc()).all()

    return templates.TemplateResponse(
        "admin_edit.html",
        {
            "request": request,
            "user": current_user,
            "book": book,
            "users": users,
        },
    )


@router.post("/books/{book_id}/edit")
def edit_book(
    book_id: int,
    title: str = Form(...),
    author: str = Form(...),
    owner_id: int = Form(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
) -> RedirectResponse:
    # Persist admin edits to the database.
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    owner = db.query(models.User).filter(models.User.id == owner_id).first()
    if not owner:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    book.title = title
    book.author = author
    book.owner_id = owner.id
    db.commit()

    return RedirectResponse(url="/admin/books", status_code=status.HTTP_303_SEE_OTHER)
