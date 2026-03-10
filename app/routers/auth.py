from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .. import models
from ..core.config import settings
from ..core.security import create_access_token, hash_password, verify_password
from ..dependencies import get_db
from ..schemas import Token
from ..templates import templates

router = APIRouter(prefix="/auth", tags=["auth"])


def _authenticate_user(db: Session, username: str, password: str) -> models.User | None:
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


@router.get("/register", response_class=HTMLResponse)
def register_form(request: Request) -> HTMLResponse:
    # Serve the registration form for browser users.
    return templates.TemplateResponse(
        "register.html",
        {"request": request, "message": None, "user": None},
    )


@router.post("/register", response_class=HTMLResponse)
def register_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    admin_code: str = Form(""),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    # Create a new user with an optional admin role (admin code required).
    existing_user = db.query(models.User).filter(models.User.username == username).first()
    if existing_user:
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "message": "Username already exists. Please choose another.",
                "user": None,
            },
        )

    role = "admin" if admin_code == settings.ADMIN_REGISTRATION_CODE else "user"

    user = models.User(
        username=username,
        hashed_password=hash_password(password),
        role=role,
    )
    db.add(user)
    db.commit()

    response = RedirectResponse(url="/auth/login", status_code=status.HTTP_303_SEE_OTHER)
    return response


@router.get("/login", response_class=HTMLResponse)
def login_form(request: Request) -> HTMLResponse:
    # Serve the login form for browser users.
    return templates.TemplateResponse(
        "login.html",
        {"request": request, "message": None, "user": None},
    )


@router.post("/login", response_class=HTMLResponse)
def login_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    # Validate credentials and set a JWT token in an HttpOnly cookie.
    user = _authenticate_user(db, username, password)
    if not user:
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "message": "Invalid username or password.", "user": None},
        )

    token = create_access_token({"sub": user.username, "role": user.role})
    response = RedirectResponse(url="/books", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie(
        "access_token",
        f"Bearer {token}",
        httponly=True,
        samesite="lax",
    )
    return response


@router.post("/token", response_model=Token)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Token:
    # OAuth2-compatible token endpoint for API clients.
    user = _authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    token = create_access_token({"sub": user.username, "role": user.role})
    return Token(access_token=token, token_type="bearer")


@router.get("/logout")
def logout_user() -> RedirectResponse:
    # Clear the auth cookie and return to the login page.
    response = RedirectResponse(url="/auth/login", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie("access_token")
    return response
