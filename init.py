#!/usr/bin/env python3
"""
FastAPI Project Generator (fastapi-blueprint)
Generates a production-ready FastAPI project with Service-Repository pattern.

Usage:
    python create_fastapi_project.py <project_name>

Example:
    python create_fastapi_project.py my-app
"""

import os
import sys
import textwrap
import io

# Fix encoding untuk Windows terminal
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")


def write(path: str, content: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(content).lstrip())
    print(f"  created: {path}")


def create_project(name: str):
    base = name
    app = f"{base}/app"

    print(f"\n[*] Creating FastAPI project: {name}\n")

    # ── Directories ──────────────────────────────────────────────────────────
    dirs = [
        f"{app}/api/routes",
        f"{app}/core",
        f"{app}/models",
        f"{app}/repositories",
        f"{app}/schemas",
        f"{app}/services",
        f"{app}/utils",
        f"{base}/frontend",
        f"{base}/uploads",
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)

    # ── __init__.py files ────────────────────────────────────────────────────
    for d in [app, f"{app}/api", f"{app}/api/routes", f"{app}/core",
              f"{app}/models", f"{app}/repositories", f"{app}/schemas",
              f"{app}/services", f"{app}/utils"]:
        open(f"{d}/__init__.py", "w").close()

    # ── .env ─────────────────────────────────────────────────────────────────
    write(f"{base}/.env", """
        APP_NAME = "{project_name}"
        APP_VERSION = "1.0.0"
        SECRET_KEY = "changeme"

        # Database Mode: 'sqlite' or 'postgres'
        DATABASE_MODE = "sqlite"

        # Required for Postgres
        DB_USER = "postgres"
        DB_PASSWORD = "postgres"
        DB_NAME = "{project_name}-db"
        DB_HOST = "localhost"
        DB_PORT = "5432"
    """.replace("{project_name}", name))

    # ── .gitignore ────────────────────────────────────────────────────────────
    write(f"{base}/.gitignore", """
        .venv/
        __pycache__/
        *.pyc
        .env
        uploads/
        .python-version
    """)

    # ── pyproject.toml ────────────────────────────────────────────────────────
    write(f"{base}/pyproject.toml", f"""
        [project]
        name = "{name}"
        version = "0.1.0"
        description = ""
        readme = "README.md"
        requires-python = ">=3.11"
        dependencies = [
            "fastapi>=0.115.0",
            "uvicorn>=0.30.0",
            "sqlalchemy>=2.0.0",
            "psycopg2-binary>=2.9.0",
            "pydantic-settings>=2.0.0",
            "pydantic[email]>=2.0.0",
            "python-multipart>=0.0.9",
            "apscheduler>=3.10.0",
            "requests>=2.31.0",
        ]
    """)

    # ── main.py (root, for running) ───────────────────────────────────────────
    write(f"{base}/main.py", """
        import uvicorn

        if __name__ == "__main__":
            uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
    """)

    # ── app/core/config.py ────────────────────────────────────────────────────
    write(f"{app}/core/config.py", """
        from pydantic_settings import BaseSettings
        from functools import lru_cache


        class Settings(BaseSettings):
            APP_NAME: str
            APP_VERSION: str

            DATABASE_MODE: str = "sqlite"  # sqlite | postgres

            DB_HOST: str = "localhost"
            DB_PORT: int = 5432
            DB_USER: str = "postgres"
            DB_PASSWORD: str = "postgres"
            DB_NAME: str = "app-db"

            SECRET_KEY: str

            class Config:
                env_file = ".env"
                env_file_encoding = "utf-8"


        @lru_cache()
        def get_settings() -> Settings:
            return Settings()
    """)

    # ── app/core/database.py ──────────────────────────────────────────────────
    write(f"{app}/core/database.py", """
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker, DeclarativeBase
        from app.core.config import get_settings

        settings = get_settings()

        if settings.DATABASE_MODE == "postgres":
            DATABASE_URL = (
                f"postgresql://{settings.DB_USER}:{settings.DB_PASSWORD}"
                f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
            )
            engine = create_engine(DATABASE_URL)
        else:
            # SQLite default
            DATABASE_URL = "sqlite:///./sql_app.db"
            # connect_args={"check_same_thread": False} hanya untuk SQLite
            engine = create_engine(
                DATABASE_URL, connect_args={"check_same_thread": False}
            )

        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


        class Base(DeclarativeBase):
            pass
    """)

    # ── app/core/logger.py ────────────────────────────────────────────────────
    write(f"{app}/core/logger.py", """
        import logging


        def setup_logger(name: str = "app") -> logging.Logger:
            # Gunakan uvicorn logger agar format konsisten
            return logging.getLogger("uvicorn.error")


        logger = setup_logger()
    """)

    # ── app/core/scheduler.py ─────────────────────────────────────────────────
    write(f"{app}/core/scheduler.py", """
        from apscheduler.schedulers.asyncio import AsyncIOScheduler
        from apscheduler.triggers.interval import IntervalTrigger
        from app.core.logger import logger

        scheduler = AsyncIOScheduler()


        async def _tick():
            \"\"\"Contoh job — ganti dengan logika Anda.\"\"\"
            pass


        def start_scheduler():
            scheduler.add_job(
                _tick,
                trigger=IntervalTrigger(minutes=1),
                id="tick",
                replace_existing=True,
            )
            scheduler.start()
            logger.info("Scheduler started.")


        def stop_scheduler():
            scheduler.shutdown()
            logger.info("Scheduler stopped.")
    """)

    # ── app/utils/dependency.py ───────────────────────────────────────────────
    write(f"{app}/utils/dependency.py", """
        from app.core.database import SessionLocal


        def get_db():
            db = SessionLocal()
            try:
                yield db
            finally:
                db.close()
    """)

    # ── app/api/routes/health.py ──────────────────────────────────────────────
    write(f"{app}/api/routes/health.py", """
        from fastapi import APIRouter

        router = APIRouter(tags=["Health"])


        @router.get("/health")
        def health_check():
            return {"status": "ok"}
    """)

    # ── app/main.py ───────────────────────────────────────────────────────────
    write(f"{app}/main.py", """
        from fastapi import FastAPI
        from app.core.config import get_settings
        from app.core.database import Base, engine
        from app.core.logger import logger
        from app.core.scheduler import start_scheduler, stop_scheduler
        from app.api.routes.health import router as health_router

        settings = get_settings()

        app = FastAPI(
            title=settings.APP_NAME,
            version=settings.APP_VERSION,
        )


        @app.on_event("startup")
        def startup_event():
            try:
                logger.info("Connecting to database...")
                Base.metadata.create_all(bind=engine)
                logger.info("Database connected.")
            except Exception as e:
                logger.error(f"Database error: {e}")
            start_scheduler()


        @app.on_event("shutdown")
        def shutdown_event():
            stop_scheduler()


        app.include_router(health_router)
    """)

    # ── app/models/user.py ────────────────────────────────────────────────────
    write(f"{app}/models/user.py", """
        from sqlalchemy import Column, String, Boolean, TIMESTAMP
        from sqlalchemy.dialects.postgresql import UUID
        from datetime import datetime, timezone
        import uuid
        from app.core.database import Base


        class User(Base):
            __tablename__ = "users"

            id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
            name = Column(String(100), nullable=False)
            email = Column(String(255), unique=True, nullable=False)
            hashed_password = Column(String, nullable=False)
            is_active = Column(Boolean, default=True)
            created_at = Column(
                TIMESTAMP(timezone=True),
                default=lambda: datetime.now(timezone.utc)
            )
    """)

    # ── app/schemas/user.py ───────────────────────────────────────────────────
    write(f"{app}/schemas/user.py", """
        from pydantic import BaseModel, EmailStr
        from typing import Optional
        from datetime import datetime
        import uuid


        class UserCreate(BaseModel):
            name: str
            email: EmailStr
            password: str


        class UserUpdate(BaseModel):
            name: Optional[str] = None
            email: Optional[EmailStr] = None


        class UserResponse(BaseModel):
            id: uuid.UUID
            name: str
            email: str
            is_active: bool
            created_at: Optional[datetime]

            class Config:
                from_attributes = True
    """)

    # ── app/repositories/user_repository.py ──────────────────────────────────
    write(f"{app}/repositories/user_repository.py", """
        from sqlalchemy.orm import Session
        from app.models.user import User
        import uuid


        class UserRepository:

            @staticmethod
            def create(db: Session, name: str, email: str, hashed_password: str) -> User:
                user = User(
                    id=uuid.uuid4(),
                    name=name,
                    email=email,
                    hashed_password=hashed_password,
                )
                db.add(user)
                db.commit()
                db.refresh(user)
                return user

            @staticmethod
            def get_by_id(db: Session, user_id: str) -> User | None:
                return db.query(User).filter(User.id == uuid.UUID(user_id)).first()

            @staticmethod
            def get_by_email(db: Session, email: str) -> User | None:
                return db.query(User).filter(User.email == email).first()

            @staticmethod
            def get_all(db: Session) -> list[User]:
                return db.query(User).filter(User.is_active == True).all()

            @staticmethod
            def update(db: Session, user: User, name: str = None, email: str = None) -> User:
                if name:
                    user.name = name
                if email:
                    user.email = email
                db.commit()
                db.refresh(user)
                return user

            @staticmethod
            def delete(db: Session, user: User) -> None:
                user.is_active = False   # soft delete
                db.commit()
    """)

    # ── app/services/user_service.py ──────────────────────────────────────────
    write(f"{app}/services/user_service.py", """
        from sqlalchemy.orm import Session
        from app.repositories.user_repository import UserRepository
        from app.schemas.user import UserCreate, UserUpdate
        from app.core.logger import logger
        from fastapi import HTTPException
        import hashlib


        def _hash_password(password: str) -> str:
            # Ganti dengan bcrypt di production!
            return hashlib.sha256(password.encode()).hexdigest()


        class UserService:

            @staticmethod
            def create(db: Session, data: UserCreate):
                # Cek email sudah terdaftar
                existing = UserRepository.get_by_email(db, data.email)
                if existing:
                    raise HTTPException(status_code=400, detail="Email sudah terdaftar.")

                hashed = _hash_password(data.password)
                user = UserRepository.create(db, data.name, data.email, hashed)
                logger.info(f"User created: {user.id}")
                return user

            @staticmethod
            def get_all(db: Session):
                return UserRepository.get_all(db)

            @staticmethod
            def get_by_id(db: Session, user_id: str):
                user = UserRepository.get_by_id(db, user_id)
                if not user:
                    raise HTTPException(status_code=404, detail="User tidak ditemukan.")
                return user

            @staticmethod
            def update(db: Session, user_id: str, data: UserUpdate):
                user = UserService.get_by_id(db, user_id)
                updated = UserRepository.update(db, user, data.name, data.email)
                logger.info(f"User updated: {user_id}")
                return updated

            @staticmethod
            def delete(db: Session, user_id: str):
                user = UserService.get_by_id(db, user_id)
                UserRepository.delete(db, user)
                logger.info(f"User deleted (soft): {user_id}")
                return {"message": "User berhasil dihapus."}
    """)

    # ── app/api/routes/user.py ────────────────────────────────────────────────
    write(f"{app}/api/routes/user.py", """
        from fastapi import APIRouter, Depends
        from sqlalchemy.orm import Session
        from app.utils.dependency import get_db
        from app.schemas.user import UserCreate, UserUpdate, UserResponse
        from app.services.user_service import UserService
        from typing import List

        router = APIRouter(prefix="/api/v1/users", tags=["Users"])


        @router.post("", response_model=UserResponse, status_code=201)
        def create_user(data: UserCreate, db: Session = Depends(get_db)):
            return UserService.create(db, data)


        @router.get("", response_model=List[UserResponse])
        def list_users(db: Session = Depends(get_db)):
            return UserService.get_all(db)


        @router.get("/{user_id}", response_model=UserResponse)
        def get_user(user_id: str, db: Session = Depends(get_db)):
            return UserService.get_by_id(db, user_id)


        @router.put("/{user_id}", response_model=UserResponse)
        def update_user(user_id: str, data: UserUpdate, db: Session = Depends(get_db)):
            return UserService.update(db, user_id, data)


        @router.delete("/{user_id}")
        def delete_user(user_id: str, db: Session = Depends(get_db)):
            return UserService.delete(db, user_id)
    """)

    # ── app/main.py (update with user router) ────────────────────────────────
    write(f"{app}/main.py", """
        from fastapi import FastAPI
        from app.core.config import get_settings
        from app.core.database import Base, engine
        from app.core.logger import logger
        from app.core.scheduler import start_scheduler, stop_scheduler
        from app.api.routes.health import router as health_router
        from app.api.routes.user import router as user_router
        from app.models import user  # noqa: F401 - register table

        settings = get_settings()

        app = FastAPI(
            title=settings.APP_NAME,
            version=settings.APP_VERSION,
        )


        @app.on_event("startup")
        def startup_event():
            try:
                logger.info("Connecting to database...")
                Base.metadata.create_all(bind=engine)
                logger.info("Database connected.")
            except Exception as e:
                logger.error(f"Database error: {e}")
            start_scheduler()


        @app.on_event("shutdown")
        def shutdown_event():
            stop_scheduler()


        app.include_router(health_router)
        app.include_router(user_router)
    """)

    print(f"\n[OK] Project '{name}' created successfully using fastapi-blueprint template!")
    print(f"\nNext steps:")
    print(f"  cd {name}")
    print(f"  uv sync")
    print(f"  # Edit .env to switch from SQLite to Postgres if needed")
    print(f"  uv run python main.py")
    print(f"\nEndpoints yang sudah siap:")
    print(f"  GET  /health")
    print(f"  POST /api/v1/users")
    print(f"  GET  /api/v1/users")
    print(f"  GET  /api/v1/users/{{id}}")
    print(f"  PUT  /api/v1/users/{{id}}")
    print(f"  DELETE /api/v1/users/{{id}}")
    write(f"{base}/README.md", f"""
        # {name}

        This project was generated using **fastapi-blueprint**.

        ## 🚀 Features
        - **Service-Repository Pattern**: Clean separation of concerns for scalable code.
        - **Dual Database Support**: SQLite for local development, PostgreSQL for production.
        - **Background Tasks**: Built-in APScheduler support.
        - **Modern Tooling**: Managed with `uv` for lightning-fast setup.
        - **Ready-to-use CRUD**: Includes a full User entity example (Model, Repo, Service, API).
        - **Structured Logging**: Pre-configured Uvicorn logging.

        ## 🛠️ Setup

        1. **Install Dependencies**:
           ```bash
           uv sync
           ```

        2. **Configure Environment**:
           The project uses SQLite by default. To use PostgreSQL, update `.env`:
           ```env
           DATABASE_MODE = "postgres"
           DB_HOST = "localhost"
           ...
           ```

        3. **Run the App**:
           ```bash
           uv run python main.py
           ```

        ## 📂 Structure
        ```
        {name}/
        ├── app/
        │   ├── api/routes/     # API Endpoints
        │   ├── core/           # Core configurations (DB, Logger, Scheduler)
        │   ├── models/         # SQLAlchemy models
        │   ├── repositories/   # Database access layer
        │   ├── schemas/        # Pydantic models (Request/Response)
        │   ├── services/       # Business logic layer
        │   └── utils/          # Shared utilities
        └── main.py             # App entry point
        ```
    """)

    print(f"\nHappy coding!\n")



if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python create_fastapi_project.py <project-name>")
        sys.exit(1)

    project_name = sys.argv[1]
    create_project(project_name)
