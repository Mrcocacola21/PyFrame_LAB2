from fastapi import FastAPI, Request
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from .db import Base, engine
from .routers import admin, auth, books

app = FastAPI(title="Favorite Books List")

# Static files (CSS, images, etc.)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.on_event("startup")
def on_startup() -> None:
    # Create database tables at startup for a fresh lab environment.
    Base.metadata.create_all(bind=engine)


@app.exception_handler(HTTPException)
async def auth_redirect_handler(request: Request, exc: HTTPException):
    # Redirect browser users to the login form when not authenticated.
    if exc.status_code == 401 and "text/html" in request.headers.get("accept", ""):
        return RedirectResponse(url="/auth/login")

    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.get("/")
def root() -> RedirectResponse:
    return RedirectResponse(url="/books")


app.include_router(auth.router)
app.include_router(books.router)
app.include_router(admin.router)
