# lab2

FastAPI application for managing a favorite books list with user authentication and an admin panel.

## Features

- User registration and login
- JWT-based authentication with an HttpOnly cookie for browser sessions
- Personal book list for each user
- Admin role with access to all books and reassignment/editing controls
- SQLite database created automatically on startup

## Requirements

- Python 3.12+
- `uv`

## Setup

This project uses `uv` only.

```powershell
uv sync
```

## Run the application

```powershell
uv run uvicorn app.main:app --reload
```

Open the app at `http://127.0.0.1:8000`.

## Default admin registration code

The default admin registration code is:

```text
lab-admin
```

It is defined in `app/core/config.py`. Change it before using the project outside a lab environment.

## Run tests

```powershell
uv run python -m unittest discover -s tests
```

## Project structure

```text
app/
  core/         configuration and security helpers
  routers/      auth, books, and admin routes
  static/       CSS assets
  templates/    Jinja2 templates
  db.py         SQLAlchemy engine and session setup
  main.py       FastAPI application entrypoint
  models.py     database models
  schemas.py    Pydantic schemas
tests/
  test_security.py
```

## Notes

- The SQLite database file is stored as `app.db` in the project root.
- Tables are created automatically when the app starts.
