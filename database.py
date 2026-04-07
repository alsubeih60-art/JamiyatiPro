from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# -------------------------------
# Database URL
# -------------------------------
SQLALCHEMY_DATABASE_URL = "sqlite:///./jamiyati.db"

# -------------------------------
# Engine
# -------------------------------
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# -------------------------------
# Session
# -------------------------------
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# -------------------------------
# Base
# -------------------------------
Base = declarative_base()

# -------------------------------
# Dependency
# -------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -------------------------------
# INIT DB
# -------------------------------
def init_db(hash_password_func):
    import models

    # إنشاء الجداول
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # إنشاء Admin User فقط (بدون group_id)
        if not db.query(models.User).filter(models.User.email == "admin@example.com").first():
            admin_user = models.User(
                name="Admin",
                email="admin@example.com",
                password=hash_password_func("admin123"),
                role="admin"
            )
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)

    finally:
        db.close()